# Jev calibration experiments

Code, data and figures for the article
[Jev is Poorly Calibrated](https://maximumeffort.substack.com/p/jev-is-poorly-calibrated)
(Maximum Effort, Minimum Reward).

Jev (TypeSafe "System One", model `jev-1.13.0`) answers a multiple-choice question with a
probability for each option. These experiments ask Jev physics questions whose answer is a known
probability law, and compare Jev's probabilities with the exact ones. Then they test whether Jev
can name the correct law, and whether it can do the arithmetic that the law needs.

![Figure 1: calibration of Jev's answers by family](figures/Figure_1.png)

## Results in the article

The article does not number its figures. In this repository, a figure number is the number of its
experiment. Figure 0 is the method example for Experiment 1.

| Article section | Experiment | Result | Figures, in article order |
| --- | --- | --- | --- |
| Methods; Naive Calibration Results | 1 · Calibration | Mean TV 0.518 [0.513, 0.523] over 1,000 settings. A flat answer scores 0.546. Uniform: Jev 0.77, flat 0.39. | `Table_Exp1_Gaussian`, `Figure_0`, `Figure_1`, `Figure_S1` |
| Does Jev Even Know the Right Distribution? | 2 · Family recognition | Top choice is the true family in 960 of 1,000 settings. All 40 misses are Gamma templates answered "Exponential". For 20 of them (shape k = 1) the two laws are the same, so 980 answers are correct. | `Figure_2` |
| Can Jev do Math? | 6 · Math ladder | Top choice within one choice of the truth: 138 of 140 draws in tasks 0–6 (copy to k_B T), 15 of 60 in tasks 7–9 (√(k_B T / m) and the two gas speeds). | `Table_Exp6`, `Figure_6_examples`, `Figure_6` |
| Can Jev do Math? | 7 · Failure analysis, with controls | Probability within ×1.5 of the truth: 0.94 for a × b, 0.66 for a × b / c and 0.38 for √(a × b / c). With powers of ten in a and c, it is 0.09. A shift of the choices by 0.5 decade moves Jev's answer by 0.076 decade or less (point estimates). | `Table_Exp7`, `Figure_7` |

TV is total variation distance (0 = exact, 1 = no overlap). Brackets are 95% intervals. A flat answer
puts equal probability on every choice. All figures are PNG files in [figures/](figures/), and
[figures/CAPTIONS.md](figures/CAPTIONS.md) has the method caption of each one. Every number is in
[RESULTS.md](RESULTS.md) or is a sum or maximum of numbers there.

## Experiments

The experiments are numbered in the order they were run. Experiments 3, 4 and 5 ran between
Experiments 2 and 6. They are not in the article; they are in [supplementary/](supplementary/README.md).

```
Experiment 1  Calibration              experiments/exp1.py    data/exp1   1,000 requests
  validity checks (offline)            experiments/audit.py   data/audit  answer-centre source, flat-guess baseline
Experiment 2  Family recognition       experiments/exp2.py    data/exp2   1,000 requests
Experiment 6  Math ladder              experiments/exp6.py    data/exp6     200 requests
  menu regression (offline)            experiments/audit.py   data/audit
Experiment 7  Failure analysis         experiments/exp7.py    data/exp7     240 requests
  controls RC1, RC2                    experiments/exp7c.py   data/exp7c     40 requests
Supplementary (not in the article)
Experiment 3  Family and parameters    supplementary/experiments/exp3.py   data/exp3   1,000 requests
Experiment 4  Grammar                  supplementary/experiments/exp4.py   data/exp4     356 requests
Experiment 5  Shape-group fit          supplementary/experiments/exp5.py   data/exp5   offline
```

| Experiment | What Jev is asked | Score |
| --- | --- | --- |
| 1 · Calibration | A scenario, then the measurement question (for example "What is its signed x component of velocity, in m/s?"), on fixed answer choices: 50 for nine families, the 3–8 listed levels for Boltzmann | Total variation distance (TV) against the exact bin probabilities |
| 2 · Family recognition | The scenario and its question, then "Which distribution is appropriate for the answer to this question?", with 10 family names | Top choice; mean probability per option |
| 6 · Math ladder | One number per request, in ten tasks from copying a stated value to the mean and most probable speed of a gas particle. 50 choices: 48 bins ×1.1 apart plus two open ends. The bins shift at random in each draw. | Probability on the true choice and its two neighbours; top choice |
| 7 · Failure analysis | √(k_B T / m) and simpler versions. Each row changes one factor from the row above, except R7, which is R4 with a factor f inside the root. The choices are fixed per row. Rows R3–R7 were also sent with the choices shifted up half a decade. | Probability within ×1.5 of the truth; answer centre ÷ truth |

**Validity caveat.** Many Experiment 1 scenarios state the centre of the answer, or put it one
arithmetic step away. Where the text states the centre, Jev's top choice is within one choice of the
true median in 100% of the draws. Where the centre needs a physical relation, it is in 18%. So
Experiment 1 measures the spread of Jev's answers, not whether Jev can find their centre.
Experiments 6 and 7 were designed so that no request states its answer (except the copy control
of Experiment 6). Details: [LOG.md](LOG.md) entry 004 and the validity checks in RESULTS.md.

## Method

- **Cohort (Experiments 1 and 2).** 10 families × 5 scenario templates × 20 parameter draws =
  1,000 settings (seed 20260930, `data/cohort.json`). The families are Gaussian, Lorentzian,
  Maxwell speed, Gamma energy, Exponential, Rayleigh, Uniform, Poisson, Binomial and Boltzmann.
  A setting id such as `G1_d00` means template G1 (the first Gaussian template), draw 0. Template
  letters: U Uniform, G Gaussian, I Binomial, L Lorentzian, X Exponential, P Poisson, B Boltzmann,
  M Maxwell speed, R Rayleigh, E Gamma energy.
- **Request form.** As in the TypeSafe tutorials: `state` is plain text, `instructions` is one
  question, and `criteria` maps each option text to an empty description. No request in
  Experiments 1, 2, 6 or 7 tells Jev to give a probability distribution. The exact requests are
  in [PROMPTS.md](PROMPTS.md).
- **Fixed answer choices.** For the nine families other than Boltzmann, the choices of a template
  do not depend on the drawn parameters, so they do not reveal the scale of the answer. The draws
  change the scale by a factor of up to 2 within a template. Boltzmann choices are the 3–8 energy
  levels listed in the scenario, so they change with the draw. Signed answers (Gaussian, Lorentzian) have 48 bins of width R/24 on [−R, R] plus
  "below −R" and "R or more". Nonnegative answers (Maxwell, Gamma, Exponential, Rayleigh) have 49
  bins of width w from 0 plus "49w or more". Uniform answers have 50 bins. Poisson has the counts
  0–48 and "49 or more", and Binomial has 0–49 (N = 49). In every setting except the Lorentzian
  ones, the bounded bins hold at least 99% of the probability. For the Lorentzian they hold at
  least 91%, because its tails are heavy.
- **Scenario text.** The templates were adapted from an earlier version of this project (not
  included). The question was separated from the scenario, and three sentences that stated part of
  the answer were removed (listed in `jev/physics.py`).
- **Score.** TV = ½ Σ |q_i − p_i| over the choices, where q is Jev's probability and p the exact
  probability of the choice. TV = 0 is exact agreement; TV = 1 means no overlap.
- **Frozen requests.** Each experiment's requests were written to `manifest.json`, with the
  SHA-256 of each payload, and committed before any request was sent.

## Repository layout

```
README.md          this file
AGENTS.md          rules and a file map for coding agents
RESULTS.md         every reported number (generated by experiments/report.py)
PROMPTS.md         exact example requests (generated by experiments/preview.py)
LOG.md             experimental log, in date order
jev/               library: API client, cohort, scenario templates and exact laws, family grids,
                   percentile profiles, the Experiment 4 grammar
experiments/       one script per experiment (exp7c.py: the Experiment 7 controls); requests.py
                   (request builders for Experiments 1-3); audit.py, report.py, preview.py
figures/           figure and table scripts, style.py and common.py (shared helpers),
                   the PNG outputs and CAPTIONS.md
data/              one folder per experiment (see below); cohort.json (the 1,000 settings and their
                   exact probabilities)
supplementary/     Experiments 3-5, with the same layout as the top level
gallery/build.py   writes gallery/*.html (not tracked), a browser of every Experiment 1-4 request
tests/             unit tests
```

In `data/exp1`, `exp2`, `exp3`, `exp6`, `exp7` and `exp7c`, `manifest.json` holds `cases`, each with
`id`, `payload` (the exact request) and `request_sha256`. `raw/<id>.json` holds Jev's `response`,
with `answers` and `usage`. `results.json` holds `summary` and one entry per setting in `settings`.
`data/exp4` has one manifest and raw folder per construction step and `trajectories.json`.
`data/exp5` and `data/audit` hold only analysis results.

## Reproduce

All responses are saved, so every command below is offline. They need Python 3.10 or later. The
committed figures regenerate byte-identical with Python 3.12.6. With another Python version, a
table rule can move by a fraction of a pixel.

```bash
python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests

# Analyses: read data/*/raw, write data/*/results.json
for e in exp1 exp2 exp6 exp7 exp7c; do .venv/bin/python -m experiments.$e analyze; done
.venv/bin/python -m experiments.audit            # data/audit/results.json

# Documents
.venv/bin/python -m experiments.report           # RESULTS.md
.venv/bin/python -m experiments.preview          # PROMPTS.md (and previews/, not tracked)

# Figures: figures/*.png (PDF and SVG copies are written too, not tracked)
for f in fig0 fig1 fig2 fig6 fig6_examples fig7 tables table_exp7 atlas; do .venv/bin/python -m figures.$f; done

.venv/bin/python -m gallery.build                # optional: gallery/*.html
```

The supplementary commands are in [supplementary/README.md](supplementary/README.md).

To send new requests, set `TYPESAFE_API_KEY` in the environment or in a `.env` file (never
committed). Then use the `generate` and `run` commands in each experiment script's docstring.
`run` resumes from saved responses and refuses a response whose request changed.
