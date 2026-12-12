"""The data DeepDive works with, from the plan to the finished report."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

SourceType = Literal["primary", "industry", "news", "blog", "upload"]
Verdict = Literal["supported", "partial", "unsupported", "contradicted"]


class SubQuestion(BaseModel):
    """One part of the user's question."""

    id: str
    title: str  # short, such as "Market size"
    question: str
    needs: str  # such as "Figures from at least 2 independent sources"
    min_sources: int = Field(default=2, ge=1, le=3)


class Search(BaseModel):
    """One web search and the addresses it found."""

    sub_question_id: str
    query: str
    urls: list[str]
    round: int


class Page(BaseModel):
    """A saved source. The full text is stored separately because it can be very long."""

    id: str
    title: str
    url: str
    domain: str  # pages with the same domain count as one source
    source_type: SourceType
    saved_at: datetime


class Claim(BaseModel):
    """One fact, and the exact words that should prove it."""

    id: str
    sub_question_id: str
    text: str
    page_id: str
    quote: str
    round: int

    # Filled in by the verifier
    quote_found: bool | None = None
    numbers_match: bool | None = None
    verdict: Verdict | None = None  # None means not checked yet, so never show it
    reason: str = ""


class Conflict(BaseModel):
    """Another source that gives a different figure for a claim."""

    topic: str
    claim_id: str
    claim_value: str
    other_page_id: str
    other_quote: str
    other_value: str


class Section(BaseModel):
    """One heading in the report and the claims under it."""

    sub_question_id: str
    heading: str
    claim_ids: list[str]


class Report(BaseModel):
    title: str
    sections: list[Section]
    gaps: list[str]  # titles of sub-questions without enough evidence
