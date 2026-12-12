import pytest
from pydantic import SecretStr

from app.config import settings
from app.llm import MissingKey, get_model


def test_missing_key_is_named(monkeypatch):
    monkeypatch.setattr(settings, "open_router_api_key", None)
    with pytest.raises(MissingKey, match="OPEN_ROUTER_API_KEY"):
        get_model("checker")


def test_each_role_gets_its_own_model_through_openrouter(monkeypatch):
    monkeypatch.setattr(settings, "open_router_api_key", SecretStr("fake-key"))
    monkeypatch.setattr(settings, "writer_model", "test/writer")
    monkeypatch.setattr(settings, "checker_model", "test/checker")

    writer, checker = get_model("writer"), get_model("checker")

    assert writer.model_name == "test/writer"
    assert checker.model_name == "test/checker"
    # Without this address, our OpenRouter key would be sent to OpenAI
    assert writer.openai_api_base == checker.openai_api_base == "https://openrouter.ai/api/v1"


def test_only_the_writer_gets_low_reasoning_effort(monkeypatch):
    monkeypatch.setattr(settings, "open_router_api_key", SecretStr("fake-key"))

    assert get_model("writer").extra_body == {
        "reasoning": {"effort": "low"},
        "provider": {"require_parameters": True},
    }
    assert get_model("checker").extra_body is None
