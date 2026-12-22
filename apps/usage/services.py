from django.utils import timezone

from apps.ranktracker.models import IndexBatch, IndexCheck, RankCheck

from .models import APIUsage


def monthly_serper_projection(*, actor, additional_requests=0):
    """Return recorded and queued Serper requests for an account this month."""
    month_start = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    used = APIUsage.objects.filter(user=actor, provider="serper", created_at__gte=month_start).count()
    active = ("PENDING", "QUEUED", "RUNNING")
    pending_ranks = RankCheck.objects.filter(
        configuration__keyword__project__owner=actor, status__in=active
    ).count()
    pending_urls = IndexCheck.objects.filter(
        batch__owner=actor, batch__method=IndexBatch.Method.SERPER, status__in=active
    ).count()
    return used + pending_ranks + pending_urls + additional_requests
