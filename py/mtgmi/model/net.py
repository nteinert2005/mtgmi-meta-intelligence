import torch
from torch import nn

N_POSITIONS = 42  # 3 packs × 14 picks in FRA


class PickModel(nn.Module):
    def __init__(self, n_cards: int, dim: int = 64):
        super().__init__()
        self.card_emb = nn.Embedding(n_cards, dim)
        self.card_bias = nn.Parameter(torch.zeros(n_cards))
        self.pos_emb = nn.Embedding(N_POSITIONS, dim)
        self.pool_mlp = nn.Sequential(
            nn.Linear(dim, dim),
            nn.ReLU(),
            nn.Linear(dim, dim),
        )
        nn.init.normal_(self.card_emb.weight, std=0.1)
        nn.init.normal_(self.pos_emb.weight, std=0.1)

    def forward(self, pack: torch.Tensor, pool: torch.Tensor, pos: torch.Tensor) -> torch.Tensor:
        pool = pool.float()
        pool_size = pool.sum(dim=1, keepdim=True).clamp(min=1)
        pool_vec = pool @ self.card_emb.weight / pool_size

        h = self.pool_mlp(pool_vec) + self.pos_emb(pos)
        scores = h @ self.card_emb.weight.T + self.card_bias
        return scores.masked_fill(pack == 0, float("-inf"))



def main() -> None:
    import numpy as np

    from mtgmi.model.dataset import PICKS_PATH

    torch.manual_seed(0)
    d = np.load(PICKS_PATH)
    val = np.flatnonzero(d["is_val"])[:5000]

    pack = torch.from_numpy(d["pack"][val])
    pool = torch.from_numpy(d["pool"][val])
    pos = torch.from_numpy(d["pack_number"][val] * 14 + d["pick_number"][val])
    y = torch.from_numpy(d["y"][val])

    model = PickModel(n_cards=pack.shape[1])
    print("parameters:", sum(p.numel() for p in model.parameters()))

    with torch.no_grad():
        scores = model(pack, pool, pos)
    print("scores:", tuple(scores.shape))
    print("not-in-pack all -inf:", bool((scores[pack == 0] == float("-inf")).all()))

    loss = nn.functional.cross_entropy(scores, y)
    expected = torch.log((pack > 0).sum(dim=1).float()).mean()
    print(f"initial loss {loss:.3f} vs expected {expected:.3f}")


if __name__ == "__main__":
    main()