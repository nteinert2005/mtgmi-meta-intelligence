import polars as pl

from mtgmi.ingest.scryfall import DATA_DIR

GAMES_DIR = DATA_DIR / "parquet" / "games"
STATS_DIR = DATA_DIR / "parquet" / "stats"

def card_names(lf: pl.LazyFrame) -> list[str]:
    return [c.removeprefix("deck_") for c in lf.collect_schema().names() if c.startswith("deck_")]


def main() -> None: 
    lf = pl.scan_parquet(GAMES_DIR / "FRA_PremierDraft.parquet")
    names = card_names(lf)
    print(len(names), names[:3])


if __name__ == "__main__":
    main() 