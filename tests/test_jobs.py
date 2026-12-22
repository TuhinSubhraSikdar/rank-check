from unittest.mock import patch

import pytest
from django.core.exceptions import ValidationError
from django.test import override_settings
from django.urls import reverse

from apps.accounts.models import User
from apps.keywords.models import Keyword
from apps.locations.models import Country, Location
from apps.projects.models import Project
from apps.ranktracker.models import KeywordLocation, RankCheck
from apps.scheduling.models import RankJob
from apps.scheduling.services import cancel_job, pause_job, queue_job
from apps.scheduling.tasks import dispatch_pending, run_check

pytestmark = pytest.mark.django_db


def test_job_confirmation_ownership_quota_and_cancel(client):
    owner = User.objects.create_user("owner", "owner@example.com", "safe-pass-987", monthly_request_quota=2)
    outsider = User.objects.create_user("other", "other@example.com", "safe-pass-987")
    project = Project.objects.create(owner=owner, name="Site", website_url="https://example.com", root_domain="example.com")
    country = Country.objects.create(name="India", iso_code="IN", google_country_code="in")
    location = Location.objects.create(owner=owner, country=country, city="Kolkata")
    for text in ("seo one", "seo two"):
        keyword = Keyword.objects.create(project=project, text=text)
        KeywordLocation.objects.create(keyword=keyword, location=location)
    client.force_login(outsider)
    assert client.get(reverse("ranktracker:run", args=[project.id])).status_code == 404
    client.force_login(owner)
    assert client.get(reverse("ranktracker:run", args=[project.id])).status_code == 200
    assert client.get(reverse("ranktracker:history"), {"status": "PENDING"}).status_code == 200
    response = client.post(reverse("ranktracker:run", args=[project.id]))
    assert response.status_code == 302
    assert RankCheck.objects.filter(job__project=project).count() == 2
    with pytest.raises(ValidationError):
        queue_job(actor=owner, project=project)
    job = RankCheck.objects.first().job
    cancel_job(actor=owner, job_id=job.id)
    assert not RankCheck.objects.filter(job=job, status="PENDING").exists()


def test_rank_job_monthly_reference_warns_but_allows_queue(client):
    owner = User.objects.create_user("owner", "owner@example.com", "safe-pass-987", monthly_request_quota=1)
    project = Project.objects.create(owner=owner, name="Site", website_url="https://example.com", root_domain="example.com")
    country = Country.objects.create(name="India", iso_code="IN", google_country_code="in")
    location = Location.objects.create(owner=owner, country=country, city="Kolkata")
    for text in ("seo one", "seo two"):
        keyword = Keyword.objects.create(project=project, text=text)
        KeywordLocation.objects.create(keyword=keyword, location=location)
    client.force_login(owner)
    preview = client.get(reverse("ranktracker:run", args=[project.id]))
    assert b"Monthly usage warning" in preview.content
    with patch("apps.ranktracker.views.dispatch_pending.delay"):
        response = client.post(reverse("ranktracker:run", args=[project.id]), follow=True)
    assert response.status_code == 200
    assert b"Monthly usage warning" in response.content
    assert RankCheck.objects.filter(job__project=project).count() == 2


@override_settings(CELERY_TASK_ALWAYS_EAGER=False)
def test_job_confirmation_keeps_checks_pending_when_broker_unavailable(client):
    owner = User.objects.create_user("owner", "owner@example.com", "safe-pass-987")
    project = Project.objects.create(
        owner=owner, name="Site", website_url="https://example.com", root_domain="example.com"
    )
    country = Country.objects.create(name="India", iso_code="IN", google_country_code="in")
    location = Location.objects.create(owner=owner, country=country, city="Kolkata")
    keyword = Keyword.objects.create(project=project, text="seo")
    KeywordLocation.objects.create(keyword=keyword, location=location)
    client.force_login(owner)
    with patch("apps.ranktracker.views.dispatch_pending.delay", side_effect=ConnectionError):
        response = client.post(reverse("ranktracker:run", args=[project.id]), follow=True)
    assert response.status_code == 200
    assert b"task broker is unavailable" in response.content
    assert RankCheck.objects.get(job__project=project).status == "PENDING"


def test_pause_and_resume_job_preserves_checks_and_tenant_boundary(client):
    owner = User.objects.create_user("owner", "owner@example.com", "safe-pass-987")
    outsider = User.objects.create_user("other", "other@example.com", "safe-pass-987")
    project = Project.objects.create(owner=owner, name="Site", website_url="https://example.com", root_domain="example.com")
    country = Country.objects.create(name="India", iso_code="IN", google_country_code="in")
    location = Location.objects.create(owner=owner, country=country, city="Kolkata")
    for text in ("seo one", "seo two"):
        keyword = Keyword.objects.create(project=project, text=text)
        KeywordLocation.objects.create(keyword=keyword, location=location)
    job = queue_job(actor=owner, project=project)
    queued, running = list(job.checks.order_by("id"))
    queued.status = "QUEUED"
    queued.save(update_fields=("status",))
    running.status = "RUNNING"
    running.save(update_fields=("status",))

    client.force_login(outsider)
    assert client.post(reverse("ranktracker:pause", args=[job.id])).status_code == 404
    client.force_login(owner)
    assert client.get(reverse("ranktracker:pause", args=[job.id])).status_code == 302
    assert not job.paused
    assert client.post(reverse("ranktracker:pause", args=[job.id])).status_code == 302
    job.refresh_from_db()
    assert (job.paused, job.status) == (True, "PAUSED")
    queued.refresh_from_db()
    running.refresh_from_db()
    assert queued.status == "PENDING"
    assert running.status == "RUNNING"
    assert b"Resume checks" in client.get(reverse("ranktracker:job", args=[job.id])).content
    assert reverse("ranktracker:job", args=[job.id]).encode() in client.get(reverse("projects:detail", args=[project.id])).content
    with pytest.raises(ValidationError):
        queue_job(actor=owner, project=project)
    assert dispatch_pending() == 0
    with patch("apps.scheduling.tasks.execute_check") as execute:
        run_check(queued.id)
    execute.assert_not_called()
    client.force_login(outsider)
    assert client.post(reverse("ranktracker:resume", args=[job.id])).status_code == 404
    client.force_login(owner)
    with patch("apps.ranktracker.views.dispatch_pending.delay"):
        assert client.post(reverse("ranktracker:resume", args=[job.id])).status_code == 302
    job.refresh_from_db()
    assert (job.paused, job.status) == (False, "RUNNING")
    with patch("apps.scheduling.tasks.run_check.delay") as dispatched:
        assert dispatch_pending() == 1
    dispatched.assert_called_once_with(queued.id)


def test_pause_does_not_overwrite_completed_result(client):
    owner = User.objects.create_user("owner", "owner@example.com", "safe-pass-987")
    project = Project.objects.create(owner=owner, name="Site", website_url="https://example.com", root_domain="example.com")
    country = Country.objects.create(name="India", iso_code="IN", google_country_code="in")
    location = Location.objects.create(owner=owner, country=country, city="Kolkata")
    keyword = Keyword.objects.create(project=project, text="seo")
    KeywordLocation.objects.create(keyword=keyword, location=location)
    job = queue_job(actor=owner, project=project)
    check = job.checks.get()
    check.status = "QUEUED"
    check.save(update_fields=("status",))

    def finish_check(*, check_id, provider):
        RankCheck.objects.filter(pk=check_id).update(status="RUNNING")
        pause_job(actor=owner, job_id=job.id)
        RankCheck.objects.filter(pk=check_id).update(status="SUCCESS")

    with patch("apps.scheduling.tasks.execute_check", side_effect=finish_check):
        run_check(check.id)
    job.refresh_from_db()
    assert (job.completed, job.status, job.paused) == (1, "COMPLETED", False)
    check.refresh_from_db()
    assert check.status == "SUCCESS"


def test_project_rank_progress_and_owner_scoped_polling(client):
    owner = User.objects.create_user("owner", "owner@example.com", "safe-pass-987")
    outsider = User.objects.create_user("other", "other@example.com", "safe-pass-987")
    project = Project.objects.create(
        owner=owner, name="Site", website_url="https://example.com", root_domain="example.com"
    )
    job = RankJob.objects.create(owner=owner, project=project, status="RUNNING", total=4, completed=2)
    progress_url = reverse("ranktracker:progress", args=[job.id])

    client.force_login(outsider)
    assert client.get(progress_url).status_code == 404
    assert client.get(reverse("ranktracker:job", args=[job.id])).status_code == 404
    assert client.get(reverse("projects:detail", args=[project.id])).status_code == 404

    client.force_login(owner)
    for url in (reverse("projects:detail", args=[project.id]), reverse("ranktracker:job", args=[job.id])):
        response = client.get(url)
        assert response.status_code == 200
        assert b'<progress value="2" max="4"' in response.content
        assert b"2 of 4 checks finished" in response.content
        assert progress_url.encode() in response.content
    assert client.get(progress_url).json() == {"status": "RUNNING", "completed": 2, "total": 4}

    RankJob.objects.filter(pk=job.id).update(status="COMPLETED", completed=4)
    assert client.get(progress_url).json() == {"status": "COMPLETED", "completed": 4, "total": 4}
