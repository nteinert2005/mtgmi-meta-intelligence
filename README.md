# MTG Meta Intelligence

Machine learning for Magic: The Gathering Limited, trained on real draft and game outcomes, not community card ratings.

The current model predicts which card a drafter takes from a pack with **65.3% top-1 accuracy**, **19.2 points** above the strongest simple baseline. It trains on a laptop CPU in under a minute.

> **Status:** early and in active development. The data pipeline, card statistics, a skill-adjusted card model and the pick model are working. The web app, the research agent and multi-set evaluation are planned. See [Roadmap](#roadmap).

## Results

Pick prediction on the FRA set, using 167,999 validation picks from 4,000 drafts the model never saw during training (±0.2 points, 95% margin of error).

| Method | Top-1 accuracy |
|---|---|
| Random card from the pack | 23.2% |
| Highest games-in-hand win rate (GIH WR) | 37.6% |
| Earliest average pick (ATA), the best baseline | 46.1% |
| **PickModel** | **65.3%** |

The gains are largest in the middle of each pack, where the right pick depends on the cards the drafter already has:

| Picks | PickModel | ATA | Gain |
|---|---|---|---|
| Pick 1 | 61.7% | 46.8% | +14.9 |
| Picks 2–5 | 56.5% | 35.1% | +21.4 |
| Picks 6–10 | 60.0% | 35.5% | +24.5 |
| Picks 11–14 | 81.7% | 70.2% | +11.5 |

Full write-ups, including setup, reproduction commands and caveats:
- [EXP-001: Pick-prediction baselines](docs/experiments/001-fra-pick-baselines.md)
- [EXP-002: Pick model](docs/experiments/002-fra-pick-model.md)

## Why not just use win rates?

17Lands users win **55%** of their games, not 50%, because players who install a tracker tend to be stronger than average. So a card's raw win rate partly measures *who plays it*, not only *how good it is*.

A logistic regression over 431,627 games estimates each card's effect on winning while holding player skill, play/draw, mulligans and the other cards in hand constant. The adjusted ranking agrees with raw GIH WR only partly (Spearman 0.73), and some cards move a long way:

| Card | GIH WR rank | Skill-adjusted rank |
|---|---|---|
| Yuriko, Blade of the Mighty | 196 | 55 |
| Perfected Theory | 208 | 68 |
| Hunter's Axe | 235 | 104 |
| Murmuring Volume | 108 | 269 |

This is a controlled association, not proof of cause and effect. The skill measure is itself partly derived from the same games.

## How the pick model works

Each card has a learned 64-number **embedding** and a learned **strength** value. For each pick:

1. The drafter's pool is summarized as the average of its cards' embeddings.
2. That summary passes through a small neural network and is combined with an embedding of the pick position (1–42), giving a vector for "what this drafter wants now."
3. Each card in the pack is scored as `want · card_embedding + card_strength`. Cards not in the pack can't be chosen.

It's trained with cross-entropy, which makes it a learned version of the conditional logit model from discrete choice economics. It has 30,183 parameters.

## Pipeline

```
Scryfall bulk data ──► card table (35,129 cards)
17Lands draft data ──► 3.4M picks  ──► 20,000-draft sample ──► baselines + PickModel
17Lands game data  ──► 431K games  ──► GIH WR + skill-adjusted card model
```

Everything streams from compressed CSV to Parquet with Polars, so a 4.5 GB draft file converts in about 6 seconds using under 1 GB of memory.

| Module | What it does |
|---|---|
| `mtgmi/ingest/scryfall.py` | Downloads Scryfall's oracle-cards bulk file, removes tokens and art cards, merges double-faced card text |
| `mtgmi/ingest/seventeen_lands.py` | Downloads 17Lands draft and game data and streams them to compact Parquet |
| `mtgmi/stats/card_stats.py` | Computes GIH WR for every card |
| `mtgmi/stats/adjusted.py` | Fits the skill-adjusted logistic regression |
| `mtgmi/model/dataset.py` | Samples drafts, splits by draft (never by pick, to avoid leakage) and builds training arrays |
| `mtgmi/model/baseline.py` | Random, GIH WR and ATA baselines |
| `mtgmi/model/net.py` | The PyTorch `PickModel` |
| `mtgmi/model/train.py` | Training loop, evaluation and saving |

## Running it

Requires Python 3.10+ and [uv](https://docs.astral.sh/uv/). All commands run from `py/`.

```bash
cd py
uv sync

# Data
uv run python -m mtgmi.ingest.scryfall
uv run python -m mtgmi.ingest.seventeen_lands

# Card statistics
uv run python -m mtgmi.stats.card_stats
uv run python -m mtgmi.stats.adjusted

# Pick model
uv run python -m mtgmi.model.dataset
uv run python -m mtgmi.model.baseline
uv run python -m mtgmi.model.train

# Tests
uv run pytest
```

Downloads total about 185 MB. Every step can be rerun safely: downloads are skipped when the file already exists and are written to a temporary file first, so an interrupted download never leaves a broken file behind.

Data and trained models are written to `data/` and `artifacts/`, which are not committed.

## Roadmap

**Done**
- [x] Data pipeline: Scryfall and 17Lands ingestion
- [x] GIH WR and a skill-adjusted card model
- [x] Pick baselines and a PyTorch pick model (EXP-001, EXP-002)

**Next, in order**

| Stage | What gets built | Done when |
|---|---|---|
| 0. Public repo | Clean generated files out of git history, push to GitHub, and add GitHub Actions running `ruff` and `pytest` on every push | The repo is public with a passing checks badge |
| 1. EXP-003: cross-set model | Cards described by features (rules-text embeddings, mana value, type) instead of per-set IDs. Train on several sets, test on an unseen one. Then publish a dated forecast for a set with no game data yet, committed to git before the data exists. | It rates cards in a set it has never seen, with accuracy reported against the per-set model and ATA, and a forecast is committed |
| 2. Coach v1 | Next.js site: a page per card (raw vs. skill-adjusted value, best fits) and a post-draft replay that grades each pick. The model runs in the browser from exported weights (JSON plus TypeScript scoring), so the site deploys statically with no Python server. | A held-out draft can be replayed pick by pick, each with the model's ranking and reason |
| 3. Coach v2 | Type in a pack and pool, get ranked picks with reasons and confidence | Recommendations blend pick prediction with outcome data (skill-adjusted values), not crowd imitation alone |
| 4. Live assist | A reader for MTG Arena's detailed log, plus a window beside the game showing coach v2's output | Works through a full live draft; respects Wizards' current third-party tool policy and event rules, and can be switched off |

Every stage ends with a short public write-up (500–800 words: what was built, the result, one surprise). Target pace: Stages 0 and 1 in about two weeks.

**Later**
- [ ] **Economics experiments:** wheel probability as option value, color signals from late picks, nested-logit pick models, and ATA as "price" against skill-adjusted value as "fundamental value"
- [ ] **Model observatory:** benchmarks, calibration and experiment history in the web app
- [ ] **Research agent:** answers questions using the project's own statistics and models, with an evaluation set that checks its numbers

## Stack

Python · uv · Polars · DuckDB · scikit-learn · PyTorch · pytest · ruff · Next.js (planned)

## Data and attribution

- Draft and game data from [17Lands](https://www.17lands.com/public_datasets), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Card data from [Scryfall](https://scryfall.com/docs/api/bulk-data).

MTG Meta Intelligence is unofficial Fan Content permitted under the Wizards of the Coast Fan Content Policy. It is not approved or endorsed by Wizards. Portions of the materials used are property of Wizards of the Coast. ©Wizards of the Coast LLC.
