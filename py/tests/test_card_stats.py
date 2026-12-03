import polars as pl 
import pytest 

from mtgmi.stats.card_stats import card_names, gih_wr

@pytest.fixture
def games() -> pl.LazyFrame:
    return pl.LazyFrame(
        {
            "won":            [True, False, True, False],
            "opening_hand_A": [1,    0,     0,    0],
            "drawn_A":        [0,    1,     0,    0],
            "deck_A":         [1,    1,     1,    1],
            "opening_hand_B": [0,    0,     1,    0],
            "drawn_B":        [0,    0,     0,    0],
            "deck_B":         [1,    1,     1,    1],
        },
        schema_overrides={c: pl.UInt8 for c in [
            "opening_hand_A", "drawn_A", "deck_A",
            "opening_hand_B", "drawn_B", "deck_B",
        ]},
    )

def test_card_names(games):
    assert card_names(games) == ["A", "B"]

def test_gih_wr_has_one_row_per_card(games):
    assert gih_wr(games).height == 2

def test_gih_wr_values(games):
    stats = {r["name"]: r for r in gih_wr(games).to_dicts()}
    assert stats["A"]["gih_wr"] == 0.5
    assert stats["A"]["gih_games"] == 2
    assert stats["B"]["gih_wr"] == 1.0
    assert stats["B"]["gih_games"] == 1