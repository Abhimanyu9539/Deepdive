"""Checks on claims and quotes that need no AI, so they are free and always give the same answer."""

import re
import unicodedata

MIN_QUOTE = 20  # characters; a shorter quote could match almost any page

# 1,200 or 1,00,000 or 2026, each with optional decimals
NUMBER = re.compile(r"(?:\d{1,3}(?:,\d{2,3})+(?!\d)|\d+)(?:\.\d+)?")
NUMBER_WORDS = "one two three four five six seven eight nine ten eleven twelve".split()


def clean_text(text: str) -> str:
    """Even out characters that look the same to a reader but not to a computer."""
    text = unicodedata.normalize("NFKC", text)  # splits joined letters, turns special spaces into normal ones
    text = re.sub("[\u00ad\u200b\ufeff]", "", text)  # invisible characters
    text = re.sub("[\u2018\u2019]", "'", text)  # curly single quotes
    text = re.sub("[\u201c\u201d]", '"', text)  # curly double quotes
    text = re.sub("[\u2010-\u2015\u2212]", "-", text)  # every kind of dash, and the minus sign
    return re.sub(r"\s+", " ", text).strip()


def find_passage(quote: str, page_text: str, around: int = 500) -> str | None:
    """Find the quote in the page. Returns it with some text either side, or None if it is not there."""
    quote = clean_text(quote)
    if len(quote) < MIN_QUOTE:
        return None

    # A hyphen at the end of a line may only split a word ("manu-" + "facturing"), or belong
    # to it ("long-" + "term"). We can't tell which, so we look both without it and with it.
    for hyphen in ("", "-"):
        page = clean_text(re.sub(r"(?<=\w)-\s*\n\s*", hyphen, page_text))
        start = page.lower().find(quote.lower())
        if start != -1:
            end = start + len(quote)
            return page[max(0, start - around) : end + around]
    return None


def numbers_in(text: str) -> set[float]:
    """Every number written in digits. 1,200 and 1200 give the same value."""
    return {float(number.replace(",", "")) for number in NUMBER.findall(text)}


def numbers_match(claim: str, source: str) -> bool:
    """True if every number in the claim is also in the source."""
    allowed = numbers_in(source)
    for value, word in enumerate(NUMBER_WORDS, start=1):
        if re.search(rf"\b{word}\b", source, re.IGNORECASE):
            allowed.add(float(value))
    return numbers_in(claim) <= allowed  # <= means "is contained in"
