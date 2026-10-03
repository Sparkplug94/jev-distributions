# Experimental log

## 001 — 2026-09-30 · Design

**Cohort.** 10 families × 5 templates × 20 parameter draws = 1,000 settings (seed 20260930;
`data/cohort.json`, never shown to Jev). Model `jev-1.13.0`. Each template has fixed answer
choices that do not depend on the drawn parameters: 50 bins for continuous and count answers,
the listed levels for Boltzmann. Draws vary each law's scale by about ×2 within a template, and
the bounded bins hold at least 99% of the probability in every setting (91% for Lorentzian).

**Prompt form.** Every request has the form of the TypeSafe tutorials: the state is plain text,
the instructions are one question, and the options are keyed by their own text with empty
descriptions. No request tells Jev to give a probability distribution. Scenario templates come
from the earlier repository; two sentences that stated part of the answer were removed (G4's
mean-square displacement, L5's frequency law). Exact requests: [PROMPTS.md](PROMPTS.md).

**Experiments.** (1) Scenario, then the measurement question, on the fixed bins. (2) Scenario and
question, then "Which distribution is appropriate for the answer to this question?", ten family
names in a per-setting shuffled order. (3) Experiment 2's question and Jev's own top answer
appended to the state, then one question per native parameter of that family on grids set from the
answer range; code builds the mixture and MAP laws. (4) Grammar: one constructor per request,
highest-probability option applied, a one-sentence task and a worked Laplace example (not one of
the ten families) in the state; code normalizes on the answer choices. (5) Offline: shape groups
from the exact laws and a one-weight fit of group-average percentile profiles. Each experiment's
requests were frozen and committed before they were sent.

## 002 — 2026-09-30 · Collection and results (new API calls)

**Collection.** Experiment 1: 1,000 requests. Experiment 2: 1,000. Experiment 3: 1,000, built from
Jev's own Experiment 2 answers. Experiment 4: 356 requests over 100 trajectories (seven
construction steps and two parameter steps). All responses report `jev-1.13.0`; no failed requests.
Numbers: [RESULTS.md](RESULTS.md).

**Results (measurements).** Experiment 1 mean TV 0.518 [0.513, 0.523]. Experiment 2: top choice
correct in 960 of 1,000; the misses are the Gamma-energy templates E2 (k = 1) and E3 (k = 1/2),
all ranked Exponential; for E2 an Exponential law is the same law as the Gamma law. Experiment 3:
mixture − direct −0.248 [−0.254, −0.243], MAP − direct −0.259; the mixture is worse than direct
for Maxwell speed and Rayleigh. Experiment 4: 40 of 100 programs usable; 72 programs contain no x
(a flat law); the other forms are exponential (e^{±λx}), Gaussian-shaped (e^{±x²}), the worked
example's Laplace shape (twice) and x² (once). Experiment 5: the fitted boundary weight sits at its
bound (1.00; unconstrained 1.42); reduction of the right-skewed group's squared deviation 51.0%.

**Observations (measurements).** Direct answers keep about 0.01–0.02 probability on most bins,
including bins far outside the true law, plus a central spike. The right-skewed group's top
percentile bin averages 8.0 times theory.

**Limitations.** One model version. Fixed bins trade resolution for not revealing the scale (the
narrowest Lorentzian half width spans about 1.7 bins). Experiment 4 depends on its task sentence,
the worked example and the argmax rule. Experiment 5's groups come from skewness thresholds on the
exact law.

## 003 — 2026-09-30 · Figures (offline)

Figures 0–5 in the layouts chosen by the author (0A; 1B; 4B panel A; 3D with Figure 1's panel A;
5C without panel C; 6B), supplementary atlases S1 and S3 (best, median and worst setting per
family), method captions in [figures/CAPTIONS.md](figures/CAPTIONS.md), and a gallery of every
request and response ([gallery/index.html](gallery/index.html)).

## 004 — 2026-10-01 · Validity review of Experiments 1 and 3 (offline)

**Finding.** Many scenarios state the value Jev is asked for, or put it one arithmetic step away.
For the centre of the answer: written in the text (or 0 by a stated symmetry) in 12 templates, one
arithmetic step in 17, a physical relation needed in 16, discrete levels in 5. Jev's top choice sits
at the true median in 100%, 87% and 18% of draws for the first three groups. In 9 templates the menu
is symmetric about the true centre. So Experiment 1's "finds the centre" measures reading, not
calibration. Experiment 1 stays a valid test of the spread, which Jev is never shown: one spike plus
a floor of about 0.01 on most choices. A flat answer scores mean TV 0.546; Jev 0.518.

**Consequence for Experiment 3.** In the 23 templates where every native parameter is written or one
step away, the parameter question is transcription: TV 0.64 → mixture 0.11, MAP 0.05. In the 27
templates where a parameter needs a physical relation: 0.42 → 0.41, MAP 0.44. The pooled gain
(0.518 → 0.270) is therefore not evidence that asking for family and parameters improves Jev's
calibration. Classifications and numbers: `experiments/audit.py`, RESULTS.md "Validity checks".

## 005 — 2026-10-01 · Experiment 6, math ladder (200 new requests)

Ten tasks × 20 draws, from copying a stated value to √(k_B T / m) with m in atomic mass units and
the mean and most probable speed of a gas particle. No state contains its answer (except the copy
task); 48 bins ×1.1 apart, window shifted at random per draw. Arithmetic tasks: top choice within
one choice of the truth in 138 of 140 draws. The three physics tasks: 2, 8 and 5 of 20; Jev's
answer is a broad hump. An earlier reading that these answers "move with T and m but too little"
used a regression without the window: with the 0.01 floor removed, the answer centre follows the
truth with weight 0.68–0.74 and the window centre with 0.13–0.33 (RESULTS.md). Figure 6; example
requests in Figure_6_examples.

## 006 — 2026-10-01 · Experiment 7, failure analysis (240 new requests)

Design reviewed twice by independent reviewers before collection. Rows change one factor at a time
from a plain 3-operation chain (R1) through powers of ten (R2), SI units with all values given (R3),
a stated amu conversion (R4), recall of the amu (R5) and of k_B (R6, Experiment 6's level 7 wording)
to a stated factor inside the root (R7). Menus are fixed per row (40 choices: 38 log-spaced bins
plus two open ends), so no menu depends on a draw; R3–R7 were also sent with the menu shifted up
half a decade. Physical draws are stratified on the answer (80–2400 m/s) with non-integer masses,
avoiding 2, 4, 28, 32, 40, 44 amu and 273, 293, 298, 300 K. Changes from the reviewed design: menus
span 6 decades (not 5) and the shift is half a decade (not one), so no true answer lies near a menu
edge. Results in RESULTS.md and Figure 7.

## 007 — 2026-10-01 · Experiment 7 controls (40 new requests)

RC1 (a × b) and RC2 (a × b / c) on R1's exact a, b and c, with menus set by R1's rule. Probability
within ×1.5 of the truth: 0.94, 0.66, then 0.38 for R1. The menu shift moved Jev's answer centre by
at most 0.08 decade for a 0.5-decade shift (R3–R7).

**Environment.** `.venv` was rebuilt on 2026-10-01 with Python 3.12.6 from requirements.txt,
because its interpreter linked to a deleted folder. Figures 0–5 were last built under Python 3.10.

## 008 — 2026-10-02 · Repository prepared for posting (offline)

The article [Jev is Poorly Calibrated](https://maximumeffort.substack.com/p/jev-is-poorly-calibrated)
uses Experiments 1, 2, 6 and 7. Changes, with no new requests:

- Experiments 3–5 moved to `supplementary/` (scripts, figures, captions, results, prompts). Their
  data stay in `data/`. The Experiment 3 validity split moved from `experiments/audit.py` to
  `supplementary/experiments/audit_exp3.py` and `data/audit/exp3_split.json`. Paths in entries
  001–007 refer to the layout before this entry.
- Only PNG figures are tracked. The PDF and SVG copies, the gallery HTML and `previews/` are written
  locally and ignored. `Table_7` is now `Table_Exp7`. Figure 0 no longer has its strip note (the
  article image blurred it out).
- Corrections to 001: three sentences that stated part of the answer were removed from the scenario
  templates, not two (listed in `jev/physics.py`). The Experiment 4 task is three sentences, not one.
  Boltzmann answer choices are the levels listed in the scenario, so they change with the draw.
- Checks: 24 unit tests pass; every figure regenerates byte-identical to its committed PNG (Figure 0
  changed only by the removed note). In a fresh clone with Python 3.10, one table rule in
  `Table_Exp6` moves by a fraction of a pixel. Every line
  of the old RESULTS.md and PROMPTS.md is in the new main or supplementary file, except the
  rewritten headers. Rerunning Experiment 4 changes two floats in `data/exp4/trajectories.json` by
  2e-16 (relative); the committed file is kept.

## Development history

Before this design, the same experiments were run with a structured state (scenario plus physical
assumptions and constants) and neutral option keys with the option text as description. On the same
1,000 settings the tutorial form's mean TV was 0.024 [0.021, 0.026] higher; the author judged this no
material change and adopted the tutorial form for every experiment. Experiment 1's requests are
byte-identical to the tutorial-form arm of that comparison, so those 1,000 responses are Experiment
1. The earlier data were removed and are not in this repository.
