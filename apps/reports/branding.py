import base64

from django.conf import settings

LOGO_PATH = settings.BASE_DIR / "static" / "img" / "ranktracker-logo.png"


def logo_bytes():
    return LOGO_PATH.read_bytes()


def logo_data_uri():
    return "data:image/png;base64," + base64.b64encode(logo_bytes()).decode("ascii")
