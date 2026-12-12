"""The one place that connects to the AI models. Both are reached through OpenRouter with one key."""

from typing import Literal

from app.config import settings
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

Role = Literal["writer", "checker"]

# The template holds only two blanks. Text put into a blank is never read as a template itself,
# so a web page full of {braces} is safe.
PROMPT = ChatPromptTemplate([("system", "{system}"), ("user", "{user}")])

# Extra OpenRouter options for the writer. Thinking is billed as output, so keep it short.
# require_parameters picks only providers that support everything we ask for.
WRITER_OPTIONS = {"reasoning": {"effort": "low"}, "provider": {"require_parameters": True}}


class MissingKey(ValueError):
    """A key we need is not in .env."""


class NoAnswer(Exception):
    """The model replied, but not with the object we asked for."""


def get_model(role: Role) -> ChatOpenAI:
    """The writer plans, researches and drafts. The checker judges the writer's claims."""
    if settings.open_router_api_key is None:
        raise MissingKey("OPEN_ROUTER_API_KEY is missing. Add it to backend/.env.")

    names = {"writer": settings.writer_model, "checker": settings.checker_model}
    return ChatOpenAI(
        model=names[role],
        base_url=settings.open_router_url,  # OpenRouter accepts the same requests as OpenAI
        api_key=settings.open_router_api_key,
        extra_body=WRITER_OPTIONS if role == "writer" else None,
    )


async def ask[T: BaseModel](role: Role, output: type[T], system: str, user: str) -> T:
    """Send a prompt to a model and get back an `output` object. `system` is our instructions."""
    model = get_model(role).with_structured_output(output, method="json_schema")
    chain = PROMPT | model  # the filled-in prompt goes straight into the model

    try:
        return await chain.ainvoke({"system": system, "user": user})
    except ValueError as error:  # Pydantic's errors are ValueErrors, such as a missing field
        raise NoAnswer(f"The {role}'s reply does not fit {output.__name__}: {error}") from error
