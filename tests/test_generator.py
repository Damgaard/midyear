import json
from pathlib import Path

import pytest

from midyear.report.generator import build_html
from midyear.report.models import DeckData

DATA_PATH = Path(__file__).parent.parent / "design" / "deck-data.json"


@pytest.fixture()
def deck_data() -> DeckData:
    raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    return DeckData.model_validate(raw)


def test_all_twelve_slides_present(deck_data: DeckData) -> None:
    out = build_html(deck_data)
    assert out.count('class="slide') == 12


def test_page_numbers_present(deck_data: DeckData) -> None:
    out = build_html(deck_data)
    for n in range(1, 13):
        assert f"{n:02d} / 12" in out or f"{n} / 12" in out


def test_donut_gradient_computed(deck_data: DeckData) -> None:
    out = build_html(deck_data)
    assert "conic-gradient" in out


def test_growth_svg_present(deck_data: DeckData) -> None:
    out = build_html(deck_data)
    assert "<svg" in out
    assert 'viewBox="0 0 1100 400"' in out


def test_bold_markers_converted(deck_data: DeckData) -> None:
    out = build_html(deck_data)
    assert "<b>" not in out
    assert '<strong class="nv">' in out


def test_office_name_in_output(deck_data: DeckData) -> None:
    out = build_html(deck_data)
    assert deck_data.office.name in out


def test_closing_slide_is_navy(deck_data: DeckData) -> None:
    out = build_html(deck_data)
    assert 'class="slide closing"' in out


def test_allocation_percentages_sum_to_100(deck_data: DeckData) -> None:
    total = sum(cls.pct for cls in deck_data.allocation.classes)
    assert total == 100


def test_liquidity_percentages_sum_to_100(deck_data: DeckData) -> None:
    total = sum(t.pct for t in deck_data.liquidity.tiers)
    assert total == 100


def test_growth_values_within_axis(deck_data: DeckData) -> None:
    y_min = deck_data.growth.yAxis.min
    y_max = deck_data.growth.yAxis.max
    for pt in deck_data.growth.series:
        assert y_min <= pt.value <= y_max, f"{pt.label}: {pt.value} outside [{y_min}, {y_max}]"
