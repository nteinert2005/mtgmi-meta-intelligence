import numpy as np
import polars as pl

from mtgmi.model.dataset import PICKS_PATH
from mtgmi.stats.card_stats import STATS_DIR


def top1_accuracy(card_score: np.ndarray, in_pack: np.ndarray, y: np.ndarray) -> float:
    scores = np.where(in_pack, card_score[None, :], -np.inf)
    return float((scores.argmax(axis=1) == y).mean())

def main() -> None:
    d = np.load(PICKS_PATH)
    names = d["names"].tolist()
    is_val = d["is_val"]

    in_pack = d["pack"][is_val] > 0
    y_val = d["y"][is_val]

    gih = pl.read_parquet(STATS_DIR / "FRA_gih_wr.parquet")
    gih_by_name = dict(zip(gih["name"], gih["gih_wr"]))
    gih_score = np.array([gih_by_name[n] for n in names])
    print("gih_wr:", top1_accuracy(gih_score, in_pack, y_val))

    y_train = d["y"][~is_val]
    pick_train = d["pick_number"][~is_val]

    counts = np.bincount(y_train, minlength=len(names))
    sums = np.bincount(y_train, weights=pick_train, minlength=len(names))
    ata = np.where(counts > 0, sums / np.maximum(counts, 1), 99.0)

    print("ata:", top1_accuracy(-ata, in_pack, y_val))


if __name__ == "__main__":
    main()