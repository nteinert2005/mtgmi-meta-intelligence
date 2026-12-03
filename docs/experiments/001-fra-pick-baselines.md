# EXP-001: Pick-prediction baselines (FRA)

**Date:** 2026-12-03
**Commit:** 857ea17
**Status:** done 

## Question
How accurately can simple rules predict which card a player takes?
These set the bar the pick model must beat. 

## Setup
- **Metric:** top-1 accuracy: how often the highest-scoring card in the pack is the one the player took
- **Reproduce:** `uv run python -m mtgmi.model.dataset` then `uv run python -m mtgmi.model.baseline`

## Results
| Baseline | How it scores cards | Top-1 accuracy | 
|---|---|---|
| Random | Uniform over cards in the pack | 23.2% |
| GIH WR | Highest games-in-hand win rate (EXP: Lesson 4 stats) | 37.6%|
| ATA | Earliest average pick, from training data only | **46.1%** |  

95% margin of error: about ±0.2 points on every number (167,999 picks).


## Findings
- *ATA beats GIH WR by 8.5 points. Why do you think players don't just take the highest-win-rate card?*
- *Neither rule looks at the pool. What does that suggest the model can add?*


## Next
Train a PyTorch pick model and beat 46.1% (EXP-002).