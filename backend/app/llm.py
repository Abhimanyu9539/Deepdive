"""The one place that connects to the AI models. Both are reached through OpenRouter with one key."""

from typing import Literal

from app.config import settings
from langchain_openai import ChatOpenAI

Role = Literal["writer", "checker"]


class MissingKey(ValueError):
    """A key we need is not in .env."""


def get_model(role: Role) -> ChatOpenAI:
    """The writer plans, researches and drafts. The checker judges the writer's claims."""
    if settings.open_router_api_key is None:
        raise MissingKey("OPEN_ROUTER_API_KEY is missing. Add it to backend/.env.")

    names = {"writer": settings.writer_model, "checker": settings.checker_model}
    return ChatOpenAI(
        model=names[role],
        base_url=settings.open_router_url,  # OpenRouter accepts the same requests as OpenAI
        api_key=settings.open_router_api_key,
    )
