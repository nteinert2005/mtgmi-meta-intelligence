# EXP-002: Pick model (FRA)

**Date:** 2026-12-03
**Commit:** 9937aa9
**Status:** done

## Question
Can a model that sees the player's pool predict picks better than the strongest baseline (ATA, 46.1%, EXP-001)?

## Setup
- **Data:** same as EXP-001: 20,000 FRA Premier Drafts (seed 42), split by draft 80/20 (seed 0)
- **Model:** `PickModel` (`mtgmi/model/net.py`), 30,183 parameters
  - 64-number embedding per card, plus one strength number (bias) per card
  - Pool summary = average of the pool's card embeddings → 2-layer MLP, plus a pick-position embedding
  - Card score = pool summary · card embedding + card bias, restricted to cards in the pack
  - Embeddings initialized small (std 0.1), so the untrained loss matches ln(pack size): 1.806 vs 1.799
- **Training:** Adam, learning rate 0.001, batch size 1,024, 5 epochs, `torch.manual_seed(0)`, CPU, about 36 seconds
- **Metric:** top-1 accuracy on the 167,999 validation picks
- **Reproduce:** `uv run python -m mtgmi.model.dataset` then `uv run python -m mtgmi.model.train`

## Results

| Method | Top-1 accuracy |
|---|---|
| Random | 23.2% |
| GIH WR | 37.6% |
| ATA (best baseline) | 46.1% |
| **PickModel** | **65.3%** |

95% margin of error: about ±0.2 points.

### Training log

| Epoch | Train loss | Val loss | Val accuracy |
|---|---|---|---|
| 1 | 1.267 | 1.049 | 60.6% |
| 2 | 0.984 | 0.946 | 64.4% |
| 3 | 0.938 | 0.932 | 64.8% |
| 4 | 0.927 | 0.923 | 65.1% |
| 5 | 0.919 | 0.918 | 65.3% |

### By pick within the pack

| Picks | PickModel | ATA | Gain |
|---|---|---|---|
| Pick 1 | 61.7% | 46.8% | +14.9 |
| Picks 2–5 | 56.5% | 35.1% | +21.4 |
| Picks 6–10 | 60.0% | 35.5% | +24.5 |
| Picks 11–14 | 81.7% | 70.2% | +11.5 |

## Findings
- The model beats the best baseline by 19.2 points overall.
- The largest gains are at picks 2–10, once the pool has taken shape. That's where the right pick depends on colors and fit, which ATA can't see.
- The model also wins at pick 1, where the pool is empty, by 14.9 points. There only the card strengths and position are in play, which means the learned card strengths rank cards better than average pick position does.
- Train and validation loss stay within 0.001 of each other, so there's no sign of overfitting. The gain per epoch is shrinking (+0.2 points at epoch 5), so this model is close to its ceiling.

## Caveats
- **This predicts what players did, not the best pick.** Copying players accurately isn't the same as drafting well. Measuring pick quality needs game outcomes.
- **One set only.** It's unknown whether the model works on a set it wasn't trained on (that's EXP-003).
- **The card embeddings are tied to FRA's card list.** As built, the model can't score cards it has never seen.
- **Pick position assumes 14-card packs** (`pack_number * 14 + pick_number`). Sets with a different pack size need a change.

## Next
- EXP-003: cross-set generalization, training on FRA and testing on another set
- Then the economics experiments, starting with wheel probability (option value)