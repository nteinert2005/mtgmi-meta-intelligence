import time 

import numpy as np 
import torch 
from torch import nn 

from mtgmi.ingest.scryfall import DATA_DIR
from mtgmi.model.dataset import PICKS_PATH
from mtgmi.model.net import PickModel

EPOCHS = 5
BATCH_SIZE = 1024
LEARNING_RATE = 1e-3
MODEL_PATH = DATA_DIR.parent / "artifacts" / "FRA_pick_model.pt"

def load_tensors():
    d = np.load(PICKS_PATH)
    pack = torch.from_numpy(d["pack"])
    pool = torch.from_numpy(d["pool"])
    pos = torch.from_numpy(d["pack_number"] * 14 + d["pick_number"])
    y = torch.from_numpy(d["y"])
    is_val = torch.from_numpy(d["is_val"])
    return pack, pool, pos, y, is_val, d["names"].tolist()


def evaluate(model, pack, pool, pos, y, idx) -> tuple[float, float, torch.Tensor]:
    model.eval()
    total_loss, correct, preds = 0.0, 0, []
    with torch.no_grad():
        for i in range(0, len(idx), 8192):
            b = idx[i : i + 8192]
            scores = model(pack[b], pool[b], pos[b])
            total_loss += nn.functional.cross_entropy(scores, y[b], reduction="sum").item()
            batch_preds = scores.argmax(dim=1)
            correct += (batch_preds == y[b]).sum().item()
            preds.append(batch_preds)
    model.train()
    return total_loss / len(idx), correct / len(idx), torch.cat(preds)



def main() -> None:
    torch.manual_seed(0)
    pack, pool, pos, y, is_val, names = load_tensors()
    train_idx = (~is_val).nonzero().squeeze(1)
    val_idx = is_val.nonzero().squeeze(1)
    print(len(train_idx), len(val_idx))

    model = PickModel(n_cards=pack.shape[1])
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)

    start = time.time()
    for epoch in range(1, EPOCHS + 1):
        order = train_idx[torch.randperm(len(train_idx))]
        running_loss, n_batches = 0.0, 0

        for i in range(0, len(order), BATCH_SIZE):
            b = order[i : i + BATCH_SIZE]
            loss = nn.functional.cross_entropy(model(pack[b], pool[b], pos[b]), y[b])

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            running_loss += loss.item()
            n_batches += 1

        val_loss, val_acc, preds = evaluate(model, pack, pool, pos, y, val_idx)
        print(f"epoch {epoch}  train_loss {running_loss / n_batches:.3f}  "
              f"val_loss {val_loss:.3f}  val_acc {val_acc:.4f}  ({time.time() - start:.0f}s)")


    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "names": names}, MODEL_PATH)
    print(f"saved to {MODEL_PATH}")


    pick_in_pack = (pos[val_idx] % 14).numpy()
    correct = (preds == y[val_idx]).numpy()
    for lo, hi, label in [(0, 1, "pick 1"), (1, 5, "picks 2-5"), (5, 10, "picks 6-10"), (10, 14, "picks 11-14")]:
        mask = (pick_in_pack >= lo) & (pick_in_pack < hi)
        print(f"{label:12s} {correct[mask].mean():.3f}")

if __name__ == "__main__":
    main()