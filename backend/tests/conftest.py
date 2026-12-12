"""Setup shared by every test. pytest finds this file by its name."""

import pytest

from app.config import settings


@pytest.fixture(autouse=True)
def temporary_data_folder(tmp_path, monkeypatch):
    """Each test gets its own empty data folder, so tests never touch real pages."""
    monkeypatch.setattr(settings, "data_dir", tmp_path)
