import polars as pl

from mtgmi.ingest.scryfall import DATA_DIR
from mtgmi.stats.card_stats import STATS_DIR

DRAFTS_PATH = DATA_DIR / "parquet" / "drafts" / "FRA_PremierDraft.parquet"
CARDS_PATH = DATA_DIR / "parquet" / "cards.parquet"
WEB_DATA_DIR = DATA_DIR.parent / "web" / "data" / "cards"

def ata(drafts: pl.LazyFrame) -> pl.DataFrame:
    """Average pick position (1-based) and pick count for every card."""
    return (
        drafts.group_by("pick")
        .agg(
            (pl.col("pick_number").mean() + 1).alias("ata"),
            pl.len().alias("times_picked"),
        )
        .rename({"pick": "name"})
        .collect()
    )


def load_cards() -> pl.DataFrame:
    """Scryfall cards, with a front-face name to match 17Lands names."""
    return pl.read_parquet(CARDS_PATH).with_columns(
        pl.col("name").str.split(" // ").list.first().alias("front_name")
    )

def build(drafts: pl.LazyFrame) -> pl.DataFrame:
    cards = load_cards()
    gih = pl.read_parquet(STATS_DIR / "FRA_gih_wr.parquet")
    adjusted = pl.read_parquet(STATS_DIR / "FRA_adjusted.parquet").select(
        "name", "adj_coef", "adj_rank", "moved"
    )
    out = (
        gih.join(adjusted, on="name", how="left")
        .join(ata(drafts), on="name", how="left")
        .join(
            cards.select("front_name", "oracle_id", "mana_cost", "cmc", "type_line",
                         "colors", "rarity", "image_url", "scryfall_uri"),
            left_on="name", right_on="front_name", how="left",
        )
    )

    return out.with_columns(
        pl.col("gih_wr").round(4),
        pl.col("adj_coef").round(3),
        pl.col("ata").round(2),
        pl.col("adj_rank").cast(pl.Int32),
        pl.col("moved").cast(pl.Int32),
    )


def main() -> None:
    out = build(pl.scan_parquet(DRAFTS_PATH))
    WEB_DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = WEB_DATA_DIR / "FRA.json"
    out.sort("gih_wr", descending=True).write_json(path)
    print(f"Wrote {out.height} cards to {path}")


if __name__ == "__main__":
    main()