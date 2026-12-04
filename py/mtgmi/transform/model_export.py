import json 
import torch
import numpy as np 

from mtgmi.model.train import MODEL_PATH
from mtgmi.transform.site_data import WEB_DATA_DIR
from mtgmi.model.dataset import PICKS_PATH
from mtgmi.model.net import PickModel

FIXTURE_DIR = WEB_DATA_DIR.parent.parent / "tests" / "fixtures"

def to_list(t) -> list: 
    return t.detach().numpy().astype("float64").round(4).tolist()


def export_fixture(ck: dict, i: int = 101) -> None:
    names = ck["names"]
    model = PickModel(len(names))
    model.load_state_dict(ck["state_dict"])
    model.eval() 

    d = np.load(PICKS_PATH)
    pack = torch.from_numpy(d["pack"][[i]])
    pool = torch.from_numpy(d["pool"][[i]])
    pos = torch.from_numpy(d["pack_number"][[i]] * 14 + d["pick_number"][[i]])

    with torch.no_grad():
        probs = torch.softmax(model(pack, pool, pos), dim=1)[0]

    in_pack = np.flatnonzero(d["pack"][i])
    fixture = {
        "pos": int(pos[0]),
        "pack": [names[j] for j in in_pack],
        "pool": {names[j]: int(d["pool"][i][j]) for j in np.flatnonzero(d["pool"][i])},
        "actual": names[int(d["y"][i])],
        "expected": {names[j]: round(float(probs[j]), 4) for j in in_pack},
    }

    FIXTURE_DIR.mkdir(parents=True, exist_ok=True)
    path = FIXTURE_DIR / f"FRA_pick_{i}.json"
    path.write_text(json.dumps(fixture, indent=2))
    print(f"Wrote fixtures for pick {i} to {path}")

def main() -> None: 
    ck = torch.load(MODEL_PATH)

    sd = ck["state_dict"]
    emb = sd["card_emb.weight"].numpy().astype("float64").round(4).tolist()

    out = {
        "names": ck["names"], 
        "dim": 64, 
        "card_emb": to_list(sd["card_emb.weight"]), 
        "card_bias": to_list(sd["card_bias"]), 
        "pos_emb": to_list(sd["pos_emb.weight"]),   # 42 × 64
        "w1": to_list(sd["pool_mlp.0.weight"]),     # 64 × 64
        "b1": to_list(sd["pool_mlp.0.bias"]),       # 64
        "w2": to_list(sd["pool_mlp.2.weight"]),     # 64 × 64
        "b2": to_list(sd["pool_mlp.2.bias"]),       # 64
    }

    path = WEB_DATA_DIR / "FRA_model.json"
    path.write_text(json.dumps(out))
    print(f"Wrote {len(emb)} embeddings to {path}")

    export_fixture(ck)


if __name__ == "__main__":
    main() 

