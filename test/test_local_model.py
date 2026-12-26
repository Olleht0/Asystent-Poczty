from types import SimpleNamespace

import pytest

from app.services import local_model


def test_generate_text_uses_configured_model(monkeypatch):
    captured = {}

    class FakeClient:
        def __init__(self, host):
            captured["host"] = host

        def chat(self, **kwargs):
            captured["chat"] = kwargs
            return SimpleNamespace(
                message=SimpleNamespace(content="  Wygenerowana odpowiedź  ")
            )

    monkeypatch.setattr(local_model.ollama, "Client", FakeClient)
    monkeypatch.setenv("OLLAMA_HOST", "http://localhost:11434")
    monkeypatch.setenv("OLLAMA_MODEL", "test-model")

    result = local_model.generate_text("system", "user")

    assert result == "Wygenerowana odpowiedź"
    assert captured["host"] == "http://localhost:11434"
    assert captured["chat"]["model"] == "test-model"
    assert captured["chat"]["messages"][0]["content"] == "system"
    assert captured["chat"]["messages"][1]["content"] == "user"


def test_generate_text_reports_connection_error(monkeypatch):
    class FailingClient:
        def __init__(self, host):
            pass

        def chat(self, **kwargs):
            raise ConnectionError("connection refused")

    monkeypatch.setattr(local_model.ollama, "Client", FailingClient)
    monkeypatch.setenv("OLLAMA_HOST", "http://localhost:11434")
    monkeypatch.setenv("OLLAMA_MODEL", "test-model")

    with pytest.raises(RuntimeError, match="Nie udało się połączyć z lokalnym modelem"):
        local_model.generate_text("system", "user")
