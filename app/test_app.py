from app import app


def test_success(monkeypatch):
    monkeypatch.setenv("FAIL_RATE", "0")
    assert app.test_client().get("/").status_code == 200


def test_forced_failure(monkeypatch):
    monkeypatch.setenv("FAIL_RATE", "1")
    client = app.test_client()
    assert client.get("/").status_code == 500
    assert b'app_requests_total{status="500"}' in client.get("/metrics").data


def test_health():
    assert app.test_client().get("/healthz").data == b"ok"
