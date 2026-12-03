import polars as pl 
from sklearn.linear_model import LogisticRegression

from mtgmi.stats.card_stats import card_names, GAMES_DIR, STATS_DIR


def build_features(lf: pl.LazyFrame) -> pl.DataFrame:
    names = card_names(lf)
    return lf.select(
        *[((pl.col(f"opening_hand_{n}") + pl.col(f"drawn_{n}")) > 0).cast(pl.Float32).alias(n) for n in names],
            pl.col("user_game_win_rate_bucket").fill_null(0.55).cast(pl.Float32).alias("skill"),
            pl.col("on_play").cast(pl.Float32).alias("on_play"),
            pl.col("num_mulligans").cast(pl.Float32).alias("mulligans"),
            pl.col("won").cast(pl.Int8).alias("won")
    ).collect()


def main() -> None: 
    lf = pl.scan_parquet(GAMES_DIR / "FRA_PremierDraft.parquet")
    names = card_names(lf)
    features = build_features(lf)
    
    X = features.drop("won").to_numpy()
    y = features["won"].to_numpy()

    model = LogisticRegression(C = 1.0, max_iter=1000)
    model.fit(X, y)

    coefs = dict(zip(features.drop("won").columns, model.coef_[0]))
    print({
        k: round(float(coefs[k]), 3) for k in ("skill", "on_play", "mulligans")
    })

    adj = pl.DataFrame({
        "name": names, 
        "adj_coef": [float(coefs[n]) for n in names]
    })

    gih = pl.read_parquet(STATS_DIR / "FRA_gih_wr.parquet")

    compare = (
        gih.join(adj, on="name")
        .filter(pl.col("gih_games") >= 500)
        .with_columns(
            pl.col("gih_wr").rank(descending=True).alias("gih_rank"),
            pl.col("adj_coef").rank(descending=True).alias("adj_rank"),
        )
        .with_columns((pl.col("gih_rank") - pl.col("adj_rank")).alias("moved"))
    )

    compare.write_parquet(STATS_DIR / "FRA_adjusted.parquet")

if __name__ == "__main__":
    main()