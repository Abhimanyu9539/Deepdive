"""Saves the pages DeepDive reads, so every quote can be checked against the full text later."""

import hashlib

from app.config import settings


def save_text(url: str, text: str) -> str:
    """Save a page's full text and return its ID. The same address and text always give the same ID."""
    page_id = hashlib.sha256(f"{url}\n{text}".encode()).hexdigest()[:16]
    folder = settings.data_dir / "pages"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{page_id}.txt").write_bytes(text.encode())  # bytes, so line breaks are kept exactly
    return page_id


def load_text(page_id: str) -> str:
    return (settings.data_dir / "pages" / f"{page_id}.txt").read_bytes().decode()
