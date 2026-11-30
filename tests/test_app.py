"""Ganze App im Demo-Modus: Seiten antworten, Daten sind da, nichts Geheimes in /api/heute."""
import argparse
import os
import shutil

import pytest

import dashboard
import server


@pytest.fixture(scope="module")
def client():
    cfg = server.load_config(argparse.Namespace(demo=True, no_calendar=False, port=None))
    app = server.create_app(cfg)
    for src in dashboard._sources.values():
        src.run()                 # einmal laden statt Hintergrund-Threads
    return app.test_client()


def test_week_view(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"<table" in r.data and b"/static/woche.js" in r.data
    c = client.get("/content")
    assert c.headers["X-Version"] and b"<table" in c.data


def test_today_api(client):
    j = client.get("/api/heute").get_json()
    assert j["status"]["untis"]["ok"] and j["day"]["slots"]
    assert j["homework"] and j["events"] and j["weather"]


def test_status_never_contains_urls(client):
    def leak():
        raise RuntimeError("Max retries exceeded with url: https://calendar.google.com/ical/geheim/basic.ics")
    src = dashboard._sources["calendar"]
    old = src.fn
    src.fn = leak
    try:
        src.run()
        body = client.get("/api/heute").get_data(as_text=True)
        assert "geheim" not in body and "calendar.google.com/ical" not in body
    finally:
        src.fn = old
        src.run()


def test_thermal_page(client):
    assert client.get("/thermal").status_code == 200
    assert "cur" in client.get("/api/thermal").get_json()


def test_week_css_has_subject_stripes(client):
    css = client.get("/static/woche.css").get_data(as_text=True)
    assert "td.normal::before" in css and ".no-school" in css and "table.compact" in css


def test_notice_from_status_file(client, tmp_path, monkeypatch):
    f = tmp_path / "notice.txt"
    f.write_text("Update läuft")
    monkeypatch.setitem(dashboard._notice, "path", str(f))
    assert client.get("/api/heute").get_json()["notice"] == "Update läuft"
    f.unlink()
    assert client.get("/api/heute").get_json()["notice"] is None


def test_app_version_follows_program_files(tmp_path):
    """Kennung für /heute und /thermal: ändert sich mit jedem Programmstand (Update), sonst nie."""
    src = os.path.dirname(os.path.abspath(server.__file__))
    app = tmp_path / "app"
    shutil.copytree(src, app, ignore=shutil.ignore_patterns("__pycache__", ".*"))
    v = server.app_version(str(app))
    assert v == server.app_version(src) == server.app_version(str(app))
    # Laufzeit-/Systemdateien und Zeitstempel zählen nicht
    (app / "__pycache__").mkdir()
    (app / "__pycache__" / "x.pyc").write_bytes(b"x")
    (app / "static" / ".DS_Store").write_bytes(b"x")
    os.utime(app / "static" / "heute.js", (0, 0))
    assert server.app_version(str(app)) == v
    for rel in ("static/heute.js", "static/heute.css", "templates/heute.html", "dashboard.py",
                "static/thermal.js", "thermal.py"):
        f = app / rel
        old = f.read_bytes()
        f.write_bytes(old + b"\n")
        assert server.app_version(str(app)) != v, rel
        f.write_bytes(old)
    assert server.app_version(str(app)) == v
