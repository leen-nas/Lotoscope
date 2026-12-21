# LOTOSCOPE — Lebanese Loto randomness audit (research package)

A reproducible statistical and machine-learning audit of the Lebanese Loto
(6 numbers from 42), run on the public record of 2,464 draws from
12 September 2002 to 14 December 2026. Draw numbers span 1 to 2,475, so 11
numbers in that range are absent from the record.

## Headline findings
- No pair, triple, time-based pattern, or ML model gives a player a usable edge.
- Hottest pair (20 & 41, 66 times): family-wise p = 0.39 over 861 pairs — not significant.
- Hottest triple (14 times, two triples tied): family-wise p = 0.83 over 11,480 triples — not significant.
- Pattern persistence across halves of the record: r = 0.05 — none.
- ML prediction: AUC 0.50 (chance); 0.86 numbers matched per ticket vs 0.857 random.
- **Borderline:** once the without-replacement design is handled correctly, the
  marginal number frequencies depart from uniformity at p = 0.048 (the standard
  asymptotic test gives p = 0.16 and misses it). This is a single, non-robust
  result, not proof of bias. See the paper.

## Contents
- `findings.html` — research dashboard (open in a browser). Findings only, no betting UI.
- `paper/LOTOSCOPE_Paper.pdf` and `.tex` — the full paper.
- `run.py` — frequency + design-correct uniformity + pair/triple family-wise tests + stability.
- `run_ml.py` — leakage-free ML prediction experiment.
- `make_figs.py` — regenerates the five figures.
- `data/loto_results_clean.csv` — the 2,464 draws (draw_number, date, weekday, n1..n6, bonus).
- `results_full.json`, `ml_results_full.json` — computed results.
- `fig/` — the five figures.
- `requirements.txt` — pinned dependency versions.

## Reproduce
    pip install -r requirements.txt
    python run.py 20000  # -> results_full.json   (Monte Carlo, 20,000 sims, seed 42, ~1.5 min)
    python run_ml.py     # -> ml_results_full.json
    python make_figs.py  # -> fig/*.png
Monte Carlo is seeded, so the numbers reproduce exactly. The reported p-values
use 20,000 simulations; `python run.py` with no argument runs 4,000 and
`python run.py 2000` runs fewer still, for a quick check. The figures use
4,000 simulations for display.

## Data provenance
Source: the official operator, La Libanaise des Jeux (https://www.lldj.com). The
CSV comes from an open-source, MIT-licensed scraper that reads the operator's
results pages and updates automatically:
https://github.com/husseinelsaadii/scrap-loto-libanais-data
That repository logs its cleaning: date corrections (day/month swaps and typos on
the official source pages) and removed duplicate rows, each with an audit trail.
So the data traces to the official source. Please credit La Libanaise des Jeux as
the source of the draw results.

## Note on the companion tool
The LOTOSCOPE website is a separate product from this research package. It is an
advice page, not a predictor: it states the true odds, and offers payout-aware
guidance (favouring spread, high-number sets, so that a win is shared with fewer
people). It does not predict draws or recommend "hot" numbers, in line with the
finding that no selection method improves the odds.
