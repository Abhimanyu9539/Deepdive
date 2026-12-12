"""The \\u codes below are characters that look alike or are invisible, so they are written out."""

import pytest

from app.text_checks import clean_text, find_passage, numbers_match


def test_curly_quotes_become_straight():
    assert clean_text("\u201cit\u2019s growing\u201d") == '"it\'s growing"'


def test_long_dashes_become_hyphens():
    assert clean_text("long\u2013term, 2025\u20142026, \u22125%") == "long-term, 2025-2026, -5%"


def test_extra_spaces_and_line_breaks_become_one_space():
    assert clean_text("  grow by 18%\n   in\u00a02026 ") == "grow by 18% in 2026"


def test_invisible_characters_are_removed():
    assert clean_text("bat\u00adtery de\u200bmand") == "battery demand"


def test_joined_letters_from_pdfs_are_separated():
    assert clean_text("\ufb01ve \ufb02oors") == "five floors"


def test_ordinary_text_stays_the_same():
    text = "Demand is forecast to grow 18% in 2026."
    assert clean_text(text) == text


# find_passage

PAGE = "We expect battery demand to grow by 18% in\n2026, compared with 27% in 2025. " + "Filler text. " * 100


def test_quote_is_found_across_a_line_break():
    assert "18% in 2026" in find_passage("battery demand to grow by 18% in 2026", PAGE)


def test_quote_style_dashes_and_capitals_do_not_matter():
    page = "The minister said \u201cit\u2019s a long\u2013term plan\u201d for the sector."
    assert find_passage('the minister said "it\'s a long-term plan"', page)


def test_words_split_at_the_end_of_a_line_are_found():
    assert find_passage("large manufacturing plants closed", "Several large manu-\nfacturing plants closed.")
    assert find_passage("a long-term supply contract", "They signed a long-\nterm supply contract.")


def test_quote_that_is_not_on_the_page_is_refused():
    assert find_passage("demand will double by 2030 worldwide", PAGE) is None


def test_two_parts_joined_with_dots_are_refused():
    assert find_passage("battery demand to grow ... compared with 27% in 2025", PAGE) is None


def test_very_short_quote_is_refused():
    assert find_passage("battery demand", PAGE) is None


def test_passage_has_some_text_around_the_quote_in_its_original_capitals():
    passage = find_passage("battery demand to grow by 18%", PAGE, around=50)
    assert passage.startswith("We expect battery demand")
    assert len(passage) < 140


# numbers_match


@pytest.mark.parametrize(
    "claim, source, expected",
    [
        ("Demand grows 18% in 2026.", "grow by 18% in 2026, compared with 27%", True),
        ("Demand grows 81% in 2026.", "grow by 18% in 2026, compared with 27%", False),
        ("The market reaches $400 billion in 2026.", "could reach $400bn by 2030", False),
        ("It sold 1,200 units.", "sold 1200 units", True),
        ("It sold 100000 cars.", "sold 1,00,000 cars", True),  # Indian style commas
        ("Prices rose 1.5%.", "rose by 1.50 percent", True),
        ("5 suppliers lead the market.", "Five suppliers lead the market", True),
        ("It grew in 2025 and 2026.", "growth in 2025,2026", True),
        ("Supply is concentrated.", "a few companies", True),  # no numbers, so nothing to check
    ],
)
def test_numbers_match(claim, source, expected):
    assert numbers_match(claim, source) is expected
