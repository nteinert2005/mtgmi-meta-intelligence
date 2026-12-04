import json 
import torch

from mtgmi.model.train import MODEL_PATH
from mtgmi.transform.site_data import WEB_DATA_DIR


def main() -> None: 
    ck = torch.load(MODEL_PATH)

    sd = ck["state_dict"]
    emb = sd["card_emb.weight"].numpy().astype("float64").round(4).tolist()
    bias = sd["card_bias"].numpy().astype("float64").round(4).tolist()

    out = {
        "names": ck["names"], 
        "dim": 64, 
        "card_emb": emb, 
        "card_bias": bias
    }

    path = WEB_DATA_DIR / "FRA_model.json"
    path.write_text(json.dumps(out))
    print(f"Wrote {len(emb)} embeddings to {path}")


if __name__ == "__main__":
    main() 