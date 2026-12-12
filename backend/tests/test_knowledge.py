from app.config import settings
from app.knowledge import load_text, save_text

URL = "https://example.org/battery-report"


def test_saved_text_comes_back_exactly():
    text = "Prices fell to \u20b9900.\r\nDemand grew 18%.\n"
    assert load_text(save_text(URL, text)) == text


def test_same_page_gets_the_same_id_and_one_file():
    first = save_text(URL, "Demand grew 18%.")
    second = save_text(URL, "Demand grew 18%.")
    assert first == second
    assert len(list((settings.data_dir / "pages").iterdir())) == 1


def test_changed_text_or_address_gets_a_new_id():
    original = save_text(URL, "Demand grew 18%.")
    assert save_text(URL, "Demand grew 12%.") != original
    assert save_text("https://example.org/other", "Demand grew 18%.") != original
