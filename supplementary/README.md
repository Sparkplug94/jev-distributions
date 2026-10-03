# Supplementary: Experiments 3–5

These experiments use the cohort of Experiments 1 and 2. Experiment 3 uses all 1,000 settings,
Experiment 4 uses draw 0 of each template (50 settings), and Experiment 5 uses Experiment 1's answers
for the 890 settings in a shape group. They ran after Experiment 2 and before Experiment 6. They are not in the article. The layout is the same as at
the top level: scripts in `experiments/`, figures in `figures/`, numbers in
[RESULTS.md](RESULTS.md), exact requests in [PROMPTS.md](PROMPTS.md). The data stay in
`data/exp3`, `data/exp4` and `data/exp5`.

| Experiment | What Jev is asked | Score | Figures |
| --- | --- | --- | --- |
| 3 · Family and parameters | Experiment 2's question and Jev's own top family are appended to the state; then one question per native parameter of that family, on fixed grids | TV of the laws that code builds from Jev's answers: the mixture over all grid values and the MAP law | `Figure_3_Process`, `Figure_3`, `Figure_S3` |
| 4 · Grammar | Build a weight program w(x) one constructor per request, with a worked Laplace example in the state | TV of the program, normalized over the answer choices | `Figure_4` |
| 5 · Shape-group fit | No requests: a one-weight fit of Experiment 1's group-average percentile profiles | Reduction of squared deviation | `Figure_5` |

## Results

- **Experiment 3.** Mean TV falls from 0.518 (direct answers, Experiment 1) to 0.270 for the
  mixture and 0.260 for the MAP law. Read the validity note below before you use this result.
- **Experiment 4.** 40 of 100 programs are usable. Mean TV is 0.829 when an unusable program
  scores 1, and 0.572 over the usable programs. 72 of the 100 programs contain no x: 19 of them are
  usable and give a flat law, and 53 are unusable.
- **Experiment 5.** The fitted weight on the boundary-mode profile is 1.00, at its bound. The fit
  removes 51.0% of the right-skewed group's squared deviation from a flat profile.

## Validity note on Experiment 3

In 23 of the 50 templates, the scenario states every native parameter that Experiment 3 asks for,
or puts it one arithmetic step away. In those templates the parameter question tests copying, not
calibration: mean TV falls from 0.64 to 0.11 (mixture). In the other 27 templates at least one
parameter needs a physical relation, and mean TV stays at 0.42 → 0.41. For example, the Uniform
scenarios state both bounds, and the Uniform TV falls from 0.77 to 0.01. The article's closing
aside mentions this kind of error (an answer stated in the prompt) without the Experiment 3 numbers. So the pooled gain (0.518 → 0.270) is not evidence that asking for the
family and its parameters improves Jev's calibration. The classification is in
[experiments/audit_exp3.py](experiments/audit_exp3.py); see also [LOG.md](../LOG.md) entry 004.

## Method notes

- **Parameter grids (Experiment 3)** are set from the answer range of the template, not from the
  true parameter values.
- **Grammar (Experiment 4).** `jev/grammar.py` defines 12 operators, x, the constants 0, 1 and 2,
  and up to three parameters. Jev's highest-probability constructor is applied at each step. Code
  normalizes the program over the answer choices, not over the true support, so code does not
  supply the physics. The worked example is a Laplace law, which is not one of the ten families.
- **Shape groups (Experiment 5)** come from the exact law. Boundary mode: the most probable value
  is the lowest possible value. Symmetric hump: |skewness| < 0.3. Right-skewed hump: skewness ≥ 0.3.

## Reproduce

Run the main analyses first (top-level [README.md](../README.md)), because the Experiment 3 and 5
analyses read the Experiment 1 results. All commands are offline. `exp4 run` rewrites
`data/exp4/trajectories.json`, and two floats change by 2e-16 (relative); restore the committed file
with `git checkout data/exp4/trajectories.json`.

```bash
.venv/bin/python -m supplementary.experiments.exp3 analyze     # 2-4 minutes
.venv/bin/python -m supplementary.experiments.exp4 run         # replays the saved responses
.venv/bin/python -m supplementary.experiments.exp5
.venv/bin/python -m supplementary.experiments.audit_exp3       # data/audit/exp3_split.json
.venv/bin/python -m supplementary.experiments.report           # supplementary/RESULTS.md
.venv/bin/python -m supplementary.experiments.preview          # supplementary/PROMPTS.md
for f in fig3 fig3_process fig4 fig5 atlas_s3; do .venv/bin/python -m supplementary.figures.$f; done
```

Figure captions: [figures/CAPTIONS.md](figures/CAPTIONS.md).
