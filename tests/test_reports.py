import csv
import io
import zipfile
from xml.etree import ElementTree

import pytest
from django.urls import reverse

from apps.accounts.models import User
from apps.projects.models import Project
from apps.reports.services import create_report, render_csv, render_html

pytestmark = pytest.mark.django_db


def test_private_standalone_report_and_csv_formula_safety(client):
    owner = User.objects.create_user("owner", "owner@example.com", "safe-pass-987")
    other = User.objects.create_user("other", "other@example.com", "safe-pass-987")
    project = Project.objects.create(owner=owner, name="=Bad project", website_url="https://example.com", root_domain="example.com")
    report = create_report(actor=owner, project=project)
    report.snapshot["rows"] = [
        {"keyword": "=unsafe", "position": 4},
        {"keyword": "missing result", "position": None},
    ]
    report.save(update_fields=["snapshot"])
    assert "'=Bad project" not in render_html(report)
    assert list(csv.reader(io.StringIO(render_csv(report).lstrip("\ufeff")))) == [
        ["Keyword", "Ranking Position"],
        ["'=unsafe", "4"],
        ["missing result", ""],
    ]
    assert "<style>" in render_html(report)
    assert "Download keyword rankings CSV" in render_html(report)
    assert "data:image/png;base64," in render_html(report)
    assert "Download branded Excel" in render_html(report)
    assert "https://github.com/tuhinsubhrasikdar" in render_html(report)
    assert "https://www.linkedin.com/in/tuhin-subhra-sikdar-139968301" in render_html(report)
    client.force_login(other)
    assert client.get(reverse("reports:preview", args=[report.id])).status_code == 404
    assert client.get(reverse("reports:download", args=[report.id, "csv"])).status_code == 404
    assert client.get(reverse("reports:download", args=[report.id, "xlsx"])).status_code == 404
    client.force_login(owner)
    assert client.get(reverse("reports:download", args=[report.id, "html"])).status_code == 200
    csv_response = client.get(reverse("reports:download", args=[report.id, "csv"]))
    assert csv_response.status_code == 200
    assert csv_response["Content-Disposition"].startswith("attachment;")
    assert list(csv.reader(io.StringIO(csv_response.content.decode("utf-8-sig"))))[1] == ["'=unsafe", "4"]
    report_list = client.get(reverse("reports:list")).content
    assert b"Download CSV" in report_list
    assert b'width="44" height="44"' in report_list
    xlsx_response = client.get(reverse("reports:download", args=[report.id, "xlsx"]))
    assert xlsx_response.status_code == 200
    assert xlsx_response["Content-Disposition"].endswith('.xlsx"')
    with zipfile.ZipFile(io.BytesIO(xlsx_response.content)) as archive:
        for name in archive.namelist():
            if name.endswith((".xml", ".rels")):
                ElementTree.fromstring(archive.read(name))
        assert archive.read("xl/media/logo.png").startswith(b"\x89PNG\r\n\x1a\n")
        worksheet = ElementTree.fromstring(archive.read("xl/worksheets/sheet1.xml"))
        cells = {cell.attrib["r"]: cell for cell in worksheet.iter()
                 if cell.tag.endswith("}c")}
        assert "=unsafe" in ElementTree.tostring(cells["A12"], encoding="unicode")
        assert cells["B12"].find("{*}v").text == "4"
        assert cells["B13"].find("{*}is") is not None
        assert b"Made by Tuhin" in archive.read("xl/worksheets/sheet1.xml")
