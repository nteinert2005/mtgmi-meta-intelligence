import json

import polars as pl

from mtgmi.model.dataset import DRAFTS_PATH, card_index, sample_drafts, split_by_draft
from mtgmi.transform.site_data import WEB_DATA_DIR

N_DRAFTS = 10
REPLAY_PATH = WEB_DATA_DIR.parent / "replays" / "FRA.json"

def replay(g: pl.DataFrame, names: list[str]) -> dict:
    g = g.sort("pack_number", "pick_number")
    picks, taken = [], {}
    for r in g.iter_rows(named=True):
        pack = [n for n in names if r[f"pack_card_{n}"]]
        pool = {n: r[f"pool_{n}"] for n in names if r[f"pool_{n}"]}
        assert pool == taken, f"pool mismatch at pack {r['pack_number']} pick {r['pick_number']}"
        picks.append({"pack": pack, "pick": r["pick"]})
        taken[r["pick"]] = taken.get(r["pick"], 0) + 1

    return {
        "id": g["draft_id"][0],
        "wins": g["event_match_wins"][0],
        "losses": g["event_match_losses"][0],
        "picks": picks
    }


def main():
    lf = pl.scan_parquet(DRAFTS_PATH)
    names, _ = card_index(lf)
    df = sample_drafts(lf)
    val = df.filter(pl.Series(split_by_draft(df)))
    ids = val["draft_id"].unique(maintain_order=True)[:N_DRAFTS]

    drafts = [replay(val.filter(pl.col("draft_id") == i), names) for i in ids]
    REPLAY_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPLAY_PATH.write_text(json.dumps(drafts))
    print(f"Wrote {len(drafts)} drafts to {REPLAY_PATH}")

if __name__ == "__main__":
    main()