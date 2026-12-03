import polars as pl

from mtgmi.ingest.scryfall import DATA_DIR

GAMES_DIR = DATA_DIR / "parquet" / "games"
STATS_DIR = DATA_DIR / "parquet" / "stats"

def card_names(lf: pl.LazyFrame) -> list[str]:
    return [c.removeprefix("deck_") for c in lf.collect_schema().names() if c.startswith("deck_")]


def gih_wr(lf: pl.LazyFrame) -> pl.DataFrame:
    rows = []
    for name in card_names(lf):
        in_hand = (pl.col(f"opening_hand_{name}") + 
                    pl.col(f"drawn_{name}")) > 0 
        rows.append(
            lf.select(
                pl.lit(name).alias("name"),
                pl.col("won").cast(pl.Float64).filter(in_hand).mean().alias("gih_wr"),
                in_hand.sum().alias("gih_games"),
            )
        )
        return pl.concat(rows).collect().sort("gih_wr", descending=True)

    
def main() -> None: 
    lf = pl.scan_parquet(GAMES_DIR / "FRA_PremierDraft.parquet")
    stats = gih_wr(lf)
    print(stats.head(3))
    print(stats.tail(3))

    STATS_DIR.mkdir(parents=True, exist_ok=True)
    stats.write_parquet(STATS_DIR / "FRA.gih_wr.parquet")

if __name__ == "__main__":
    main() 