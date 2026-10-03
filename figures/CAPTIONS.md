# Figure captions (method)

Captions are in article order. The first line under each heading gives the PNG file and the script
that writes it.
The captions of the supplementary figures (Experiments 3–5) are in
[supplementary/figures/CAPTIONS.md](../supplementary/figures/CAPTIONS.md).

Model `jev-1.13.0`. One cohort for Experiments 1 and 2: 10 families × 5 templates × 20 parameter
draws = 1,000 settings. A setting id such as `G1_d00` means template G1 (the first Gaussian
template), draw 0. For the nine families other than Boltzmann, each template has fixed answer
choices that do not depend on the drawn parameters: 50 bins for continuous and count answers. For
these nine families the drawn parameters vary each law's scale by up to a factor of 2 within a
template. Boltzmann choices are the 3–8 energy levels listed in the scenario, so they change with
the draw. Every request
has the form of the TypeSafe tutorials: the state is plain text, the instructions are one
question, and the options are keyed by their own text with empty descriptions. No request asks
for a probability distribution. Numbers are in [RESULTS.md](../RESULTS.md) and exact
requests in [PROMPTS.md](../PROMPTS.md). Intervals are 95% percentile intervals from 2,000
resamples of settings within templates (Experiment 1) or of draws (Experiments 6 and 7). TV is total variation distance: half the summed
absolute difference between Jev's probabilities and the exact probabilities of the answer
choices (0 = identical, 1 = no overlap).

## Table_Exp1_Gaussian · Experiment 1 Requests for the Five Gaussian Templates

`figures/Table_Exp1_Gaussian.png`, written by `figures/tables.py`. Draw 0 of each Gaussian
template, as sent: state, question and the first two and last two of the 50 choices. Bold marks
the words that set the centre of the answer; the requests have no formatting.

## Figure 0 · Example Query (Experiment 1)

`figures/Figure_0.png`, written by `figures/fig0.py`. One request and its response. Setting
G1_d00 (draw 0 of the Gaussian velocity template) was chosen before any score was seen. **A:**
the request as sent: the scenario (state) and the question (instructions), with the first two and
last two of the 50 answer choices. **B:** Jev's probabilities on the 50 fixed bins against the
exact bin masses (dashed). Dark orange marks probability above theory; its total is TV. **C:** the
same response moved onto 20 equal bins of the true law's cumulative probability, with height
Jev ÷ theory (1 = exact). Answer choices with no theoretical probability, such as far tails, count
in the bin at their percentile position. The strip below shows the same profile as colour; it is
the unit averaged in Figure 1B and in Figure S1.

## Figure 1 · Calibration by Family (Experiment 1)

`figures/Figure_1.png`, written by `figures/fig1.py`. All 1,000 settings. Each request gives the
scenario and the measurement question ("What is its signed x component of velocity, in m/s?").
The choices are the template's fixed bins. **A:** for each family, the setting with the median TV
of its 100, in native units; triangles mark open-ended tail choices. **B:** mean relative
probability per percentile bin (Jev ÷ theory, log colour scale), averaged over each family's 100
settings. **C:** mean TV (dot) with its 95% interval shaded; most intervals are narrower than the
dot.

## Figure S1 · Calibration Atlas (Experiment 1)

`figures/Figure_S1.png`, written by `figures/atlas.py`. All 1,000 settings of Figure 1, one row
per family, with the family's law. The first three columns show the settings with the lowest,
median and highest TV of the family's 100, in native units, with setting id and TV above each
panel. Percentile Average: the mean percentile profile (Figure 0C) on a log scale, with the middle
80% of settings shaded; flat at 1 = theory. P–P Average (probability–probability plot): Jev's
cumulative probability against the theoretical cumulative probability at each answer choice,
averaged over the 100 settings on a common grid, with the middle 80% shaded; the diagonal =
theory.

## Figure 2 · Jev's Answer to the Family Question (Experiment 2)

`figures/Figure_2.png`, written by `figures/fig2.py`. 1,000 settings. The state is the scenario
followed by its question; the instructions ask "Which distribution is appropriate for the answer
to this question?". The ten options are Gaussian (normal), Lorentzian (Cauchy), Boltzmann
(discrete energy levels), Maxwell speed, Gamma, Exponential, Poisson, Binomial, Rayleigh and
Uniform, in a shuffled order per setting. Jev's answer is its highest-probability option (no
setting has a tie). Rows: the true family of the answer; Gamma is split by its shape k, one row
per template (20 settings each), because the shape sets the family: Gamma with k = 1 is the
exponential law, so both options are correct in that row. The other families' templates differ
only in parameters that keep the family. Columns: Jev's answer. Numbers: settings with that
answer. Right: settings whose answer is correct.

## Table_Exp6 · Experiment 6 Requests, Draw 0 of Each Task

`figures/Table_Exp6.png`, written by `figures/tables.py`. Level, task, state, question and true
answer of draw 0 of each of the ten tasks, as sent. The note under the table gives the answer
menu.

## Figure 6 examples · Five Requests from Experiment 6

`figures/Figure_6_examples.png`, written by `figures/fig6_examples.py`. Five real Experiment 6
requests. For each: the task, the exact state and instructions, and the choice that holds the true
answer with its two neighbours, each with Jev's probability ("Jev's p"). Jev's top choice is added
when it is not one of those three.

## Figure 6 · Distribution of Jev's Answer ÷ True Answer, by Task (Experiment 6)

`figures/Figure_6.png`, written by `figures/fig6.py`. 200 requests: 10 tasks × 20 draws. Each
request states the inputs and asks for one number. No state contains the answer, except in the
copy task. The choices are 48 log-spaced bins with neighbours a factor 1.1 apart, plus two
open-ended choices; the window is shifted at random, so the true answer falls anywhere from choice
7 to 46 (choice 1 is 'below …'). Rows: Jev's mean probability over the task's 20 draws in each
answer cell, placed by the ratio of that cell to the true answer (one cell = a factor 1.1; log
colour, blank < 0.01). The separated end cells hold all probability beyond ×1/10.3 or ×10.3.
Right: mean probability on the choice that contains the true answer and its two neighbours, and
the number of draws whose highest-probability choice is one of those three.

## Table_Exp7 · Experiment 7 Requests, by Row

`figures/Table_Exp7.png`, written by `figures/table_exp7.py`. State template, question, tested
factor and answer menu of each Experiment 7 row and of the controls RC1 and RC2. The note under
the table gives the input ranges. The script checks the templates against draw 0 of every row in
the frozen manifests.

## Figure 7 · Distribution of Jev's Answer ÷ True Answer, by Task (Experiment 7)

`figures/Figure_7.png`, written by `figures/fig7.py`. 9 tasks × 20 draws, each one change from
the task above it, except R7, which is R4 with a stated factor f. Controls RC1 (a × b) and RC2 (a × b / c) use the same a, b and c as R1 in every
draw; R1 is a 3-operation chain on plain numbers; R2 the same with powers of ten on a and c; R3
√(k_B T / m) with k_B, T and m (in kg) stated; R4 m in atomic mass units (amu) with the conversion
factor stated; R5 without the factor; R6 also without k_B (the wording of Experiment 6's level 7);
R7 R4 with a stated factor f (0.01–100) inside the root. R3–R7 use the same (T, m) for a given
draw. Each task has one fixed menu of 40 choices (38 log-spaced bins plus two open-ended choices),
set from the input ranges, not from the draws: RC1 31.6–30,000 (bins ×1.20), RC2 3.16–30,000
(bins ×1.27), R1 1–300 (bins ×1.16), R2–R7 0.25–2.5 × 10⁵ (menu A, bins ×1.44). R3–R7 were also
sent with menu B, menu A shifted up half a decade (not shown; results in RESULTS.md). Rows: Jev's
mean probability over the 20 draws, each choice spread uniformly in log over its bin and placed by
its ratio to the true answer, on cells 0.05 decade wide (blank < 0.005); the end cells hold all
probability beyond ×0.01 or ×100, including the open-ended choices. Right: mean probability within
×1.5 of the true answer, and the median over draws of the answer centre ÷ true answer, where the
centre is the probability-weighted log-mean over the bounded bins after removing 0.01 from every
choice.
