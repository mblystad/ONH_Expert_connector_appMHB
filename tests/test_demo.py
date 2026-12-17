"""Verify a clean demo can use the shipped interface without outbound HTTP."""

import httpx
from fastapi.testclient import TestClient

from app import main


def test_offline_demo(tmp_path, monkeypatch):
    def unexpected_loader(*args, **kwargs):
        raise AssertionError("The demo must not load production staff or models.")

    requests = []

    async def no_outbound_http(self, request):
        requests.append(request.url)
        raise AssertionError("The demo must not make outbound HTTP requests.")

    monkeypatch.setattr(main, "load_staff_profiles", unexpected_loader)
    monkeypatch.setattr(main, "load_models_config", unexpected_loader)
    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", no_outbound_http)

    exports = tmp_path / "exports"
    app = main.create_app(demo=True, export_dir=exports)
    assert app.state.vector_store is None
    assert not app.state.cache_manager.enabled

    with TestClient(app) as client:
        home = client.get("/").text
        assert "Demo med fiktive profiler" in home
        assert 'id="tryExampleBtn"' in home
        assert "Prøv et eksempel" in home
        assert client.get("/static/app.js").status_code == 200
        analyzed = client.post(
            "/analyze-topic",
            files={"files": ("topic.txt", b"hukommelse oppmerksomhet", "text/plain")},
        )
        assert analyzed.status_code == 200, analyzed.text
        assert "hukommelse" in analyzed.json()["themes"]

        matches = client.post("/match", json={"themes": analyzed.json()["themes"]})
        assert matches.status_code == 200, matches.text
        match = matches.json()["results"][0]
        assert match["name"] == "Demoprofil A"
        citation = match["citations"][0]
        source = client.get(citation["url"])
        assert source.status_code == 200
        assert citation["snippet"] in source.text

        assert client.post("/shortlist", json={"items": [match]}).status_code == 200
        assert client.get("/shortlist").json()["items"][0]["name"] == "Demoprofil A"
        assert client.post("/shortlist/export", json={"format": "json"}).status_code == 200
        assert client.post("/shortlist/export", json={"format": "pdf"}).status_code == 200

    assert len(list(exports.glob("*.json"))) == 2
    assert len(list(exports.glob("*.pdf"))) == 1
    assert requests == []
