import json
from types import SimpleNamespace

import httpx2
import pytest
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, SecretStr

from app.config import settings
from app.llm import MissingKey, NoAnswer, ask, get_model

# get_model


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


# ask


class Answer(BaseModel):
    """The object we ask for in these tests."""

    verdict: str
    reason: str


@pytest.fixture
def openrouter(monkeypatch):
    """LangChain's real model class, but a function answers instead of OpenRouter. Free and offline."""
    fake = SimpleNamespace(reply='{"verdict": "supported", "reason": "The page says so."}', request=None)

    def answer(request):
        fake.request = json.loads(request.content)
        choice = {"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": fake.reply}}
        reply = {"id": "1", "object": "chat.completion", "created": 0, "model": "fake", "choices": [choice]}
        return httpx2.Response(200, json=reply)

    client = httpx2.AsyncClient(transport=httpx2.MockTransport(answer))
    model = ChatOpenAI(model="fake", api_key="fake", http_async_client=client)
    monkeypatch.setattr("app.llm.get_model", lambda role: model)
    return fake


async def test_answer_comes_back_as_the_object_we_asked_for(openrouter):
    answer = await ask("checker", Answer, "You check claims.", "Is it true?")
    assert answer == Answer(verdict="supported", reason="The page says so.")


async def test_the_object_is_requested_without_forcing_a_tool_call(openrouter):
    await ask("checker", Answer, "You check claims.", "Is it true?")
    assert openrouter.request["response_format"]["json_schema"]["name"] == "Answer"
    assert "tool_choice" not in openrouter.request  # Claude Sonnet 5.6 refuses forced tool calls


async def test_braces_in_a_web_page_reach_the_model_unchanged(openrouter):
    page = 'code: {"a": {b}} and {system}'
    await ask("checker", Answer, "You check claims.", page)
    assert [message["content"] for message in openrouter.request["messages"]] == ["You check claims.", page]


@pytest.mark.parametrize(
    "reply",
    [
        "I think it is supported.",  # ordinary text
        '{"verdict": "supported"}',  # a field is missing
        None,  # nothing at all
    ],
)
async def test_a_reply_that_is_not_the_object_is_an_error(openrouter, reply):
    openrouter.reply = reply
    with pytest.raises(NoAnswer, match="does not fit Answer"):
        await ask("checker", Answer, "You check claims.", "Is it true?")


async def test_missing_key_is_still_named(monkeypatch):
    monkeypatch.setattr(settings, "open_router_api_key", None)
    with pytest.raises(MissingKey):
        await ask("checker", Answer, "You check claims.", "Is it true?")
