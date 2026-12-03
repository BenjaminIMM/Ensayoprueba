import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app import app


def test_index():
    assert app.test_client().get("/").status_code == 200


def test_health():
    assert app.test_client().get("/health").get_json() == {"status": "ok"}


def test_hello_escapa_html():
    r = app.test_client().get("/hello?name=<script>alert(1)</script>")
    assert b"<script>" not in r.data


def test_error_500():
    assert app.test_client().get("/error").status_code == 500


def test_metrics_expone_contador():
    c = app.test_client()
    c.get("/")
    assert b"http_requests_total" in c.get("/metrics").data
