from pathlib import Path

import polars as pl

from mtgmi.ingest.scryfall import DATA_DIR, download

DRAFT_CARD_PREFIXES = ("pack_card_", "pool_")
GAME_CARD_PREFIXES = ("opening_hand_", "drawn_", "tutored_", "deck_", "sideboard_")

DRAFT_KEEP = [
    "draft_id", "draft_time", "rank", "event_match_wins", "event_match_losses",
    "pack_number", "pick_number", "pick",
    "user_n_games_bucket", "user_game_win_rate_bucket",
]
GAME_KEEP = [
    "draft_id", "game_time", "rank", "main_colors", "splash_colors",
    "on_play", "num_mulligans", "num_turns", "won",
    "user_n_games_bucket", "user_game_win_rate_bucket",
]
BASE_URL = "https://data.17landscapes.com/analysis_data"

def draft_url(set_code: str, event: str = "PremierDraft") -> str: 
    return f"{BASE_URL}/draft_data/draft_data_public.{set_code}.{event}.csv.gz"

def game_url(set_code: str, event: str = "PremierDraft") -> str: 
    return f"{BASE_URL}/game_data/game_data_public.{set_code}.{event}.csv.gz"

def to_parquet(raw_path: Path, out: Path, card_prefixes: tuple[str, ...], keep: list[str]) -> None:
    lf = pl.scan_csv(raw_path)
    cols = lf.collect_schema().names()
    card_cols = [c for c in cols if c.startswith(card_prefixes)]


    lf = pl.scan_csv(raw_path, schema_overrides={c: pl.UInt8 for c in card_cols})

    lf = lf.select(keep + card_cols)

    out.parent.mkdir(parents=True, exist_ok=True)
    lf.sink_parquet(out)


def main() -> None: 
    """Download and convert FRA draft and game data."""
    raw_dir = DATA_DIR / "raw" / "17lands"
    parquet_dir = DATA_DIR / "parquet"

    # Draft data
    draft_path = download(draft_url("FRA"), raw_dir / "draft_data_public.FRA.PremierDraft.csv.gz")
    to_parquet(draft_path, parquet_dir / "drafts" / "FRA_PremierDraft.parquet", DRAFT_CARD_PREFIXES, DRAFT_KEEP)

    # Game data
    game_path = download(game_url("FRA", "PremierDraft"), raw_dir / "game_data_public.FRA.PremierDraft.csv.gz")
    to_parquet(game_path, parquet_dir / "games" / "FRA_PremierDraft.parquet", GAME_CARD_PREFIXES, GAME_KEEP)

if __name__ == "__main__":
    main() 