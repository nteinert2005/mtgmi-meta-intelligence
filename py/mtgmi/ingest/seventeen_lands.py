from pathlib import Path
from mtgmi.ingest.scryfall import DATA_DIR, download

import polars as pl


BASE_URL = "https://data.17landscapes.com/analysis_data"

def draft_url(set_code: str, event: str = "PremierDraft") -> str: 
    return f"{BASE_URL}/draft_data/draft_data_public.{set_code}.{event}.csv.gz"

def main() -> None: 
    """Run all three steps in order"""
    download_url = draft_url("FRA")
    dest = DATA_DIR / "raw" / "17lands" / "draft_data_public.FRA.PremierDraft.csv.gz"
    
    download_path = download(download_url, dest)
    to_parquet(download_path, DATA_DIR / "parquet" / "drafts" / "FRA_PremierDraft.parquet")


def to_parquet(raw_path: Path, out: Path) -> None:
    lf = pl.scan_csv(raw_path)
    cols = lf.collect_schema().names()
    card_cols = [c for c in cols if c.startswith(("pack_card_", "pool_"))]


    lf = pl.scan_csv(raw_path, schema_overrides={c: pl.UInt8 for c in card_cols})

    KEEP = [
        "draft_id", "draft_time", "rank", "event_match_wins", "event_match_losses",
        "pack_number", "pick_number", "pick",
        "user_n_games_bucket", "user_game_win_rate_bucket",
    ]
    lf = lf.select(KEEP + card_cols)

    out.parent.mkdir(parents=True, exist_ok=True)
    lf.sink_parquet(out)

    out.parent.mkdir(parents=True, exist_ok=True)
    lf.sink_parquet(out)

    cols = lf.collect_schema().names()
    pool = [c for c in cols if c.startswith("pool_")]
    pack = [c for c in cols if c.startswith("pack_card_")]

    (lf.head(200_000)
    .select("pack_number", "pick_number",
            pl.sum_horizontal(pool).alias("pool_size"),
            pl.sum_horizontal(pack).alias("pack_size"))
    .group_by("pack_number", "pick_number")
    .agg(pl.col("pool_size").mean(), pl.col("pack_size").mean())
    .sort("pack_number", "pick_number")
    .collect())


if __name__ == "__main__":
    main() 