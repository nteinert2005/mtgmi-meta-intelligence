import numpy as np
import polars as pl

from mtgmi.ingest.scryfall import DATA_DIR

DRAFTS_PATH = DATA_DIR / "parquet" / "drafts" / "FRA_PremierDraft.parquet"
PICKS_PATH = DATA_DIR / "processed" / "FRA_picks.npz"

def card_index(lf: pl.LazyFrame) -> tuple[list[str], dict[str, int]]:
    cols = lf.collect_schema().names()
    names = [c.removeprefix("pack_card_") for c in cols if c.startswith("pack_card_")]
    pool_names = [c.removeprefix("pool_") for c in cols if c.startswith("pool_")]
    assert names == pool_names, "pack_card_ and pool_ columns are in different orders"

    index = {name: i for i, name in enumerate(names)}
    return names, index

def sample_drafts(lf: pl.LazyFrame, n: int = 20_000, seed: int = 42) -> pl.DataFrame:
    draft_ids = lf.select(pl.col("draft_id").unique()).collect().to_series().sort()
    sample = draft_ids.sample(n=n, seed=seed)
    return lf.filter(pl.col("draft_id").is_in(sample.implode())).collect()

def split_by_draft(df: pl.DataFrame, val_fraction: float = 0.2, seed: int = 0) -> np.ndarray:
    ids = df["draft_id"].unique().sort().to_numpy()
    rng = np.random.default_rng(seed)
    rng.shuffle(ids)

    n_val = int(len(ids) * val_fraction)
    val_ids = ids[:n_val]
    return df["draft_id"].is_in(val_ids.tolist()).to_numpy()

def to_arrays(df: pl.DataFrame, names: list[str], index: dict[str, int]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    pack = df.select([f"pack_card_{n}" for n in names]).to_numpy()
    pool = df.select([f"pool_{n}" for n in names]).to_numpy()
    y = df["pick"].replace_strict(index, return_dtype=pl.Int64).to_numpy()
    return pack, pool, y

def main() -> None:
    lf = pl.scan_parquet(DRAFTS_PATH)
    names, index = card_index(lf)
    df = sample_drafts(lf)
    is_val = split_by_draft(df)
    pack, pool, y = to_arrays(df, names, index)

    PICKS_PATH.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        PICKS_PATH,
        pack=pack,
        pool=pool,
        y=y,
        is_val=is_val,
        pack_number=df["pack_number"].to_numpy(),
        pick_number=df["pick_number"].to_numpy(),
        names=np.array(names),
    )
    print(f"Saved {len(y):,} picks to {PICKS_PATH}")


if __name__ == "__main__":
    main()