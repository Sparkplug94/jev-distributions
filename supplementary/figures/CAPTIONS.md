# Supplementary figure captions (method)

Experiments 3–5 are not in the article. The first line under each heading gives the PNG file and
the script that writes it. "Main Figure N" is a figure in [figures/](../../figures/CAPTIONS.md). The cohort,
request form, intervals and TV are as in the main captions. MAP is the law at Jev's most probable
parameter values (maximum a posteriori).

## Figure 3 Process · Autoregressive Requests (Experiment 3)

`supplementary/figures/Figure_3_Process.png`, written by `supplementary/figures/fig3_process.py`.
One setting (G1_d00), with the exact request text; the repeated scenario in the second state is
shortened here. **Request 1 (Experiment 2):** the state is the scenario and its measurement
question. Jev gives a probability to each of the ten family names (shown: three names and the
other seven; the menu order is shuffled per setting). **Request 2 (Experiment 3):** Jev's top
option is appended to the state, and the request asks one question per native parameter of that
family. Both questions are in the same request, so neither answer depends on the other. The
choices of each question are a fixed grid of candidate values set from the answer range, not from
the true value (dashed). Bars: Jev's probability on each candidate. Jev puts 1.00 on the true mean,
0, and between 0 and .02 on each of the 100 candidate standard deviations. **Code**, not Jev,
applies the family's formula: the mixture law (all 101 × 100 pairs, weighted by the product of
Jev's probabilities) and the MAP law (Jev's most probable values), each summed over the 50 answer
bins of Experiment 1 and scored by TV against theory. The end points of each curve are the
open-ended tail bins.

## Figure 3 · Autoregressive Parameters (Experiment 3)

`supplementary/figures/Figure_3.png`, written by `supplementary/figures/fig3.py`. 1,000 settings.
Experiment 2's question and Jev's own top answer are appended to the state. Jev then answers one
question per native parameter of that family, for example "For that Gaussian (normal)
distribution, what is the standard deviation, in m/s?", on candidate grids set from the answer
range, not from the true values. Code builds the chosen family's law on the same 50 answer
choices. **Mixture:** the laws at every candidate tuple, weighted by the product of Jev's
parameter probabilities. **MAP:** the law at each parameter's most probable value (ties: the
median tied value). **A:** for each family, the setting with the median mixture TV of its 100 (an
unusable mixture counts as TV 1), in native units: theory, the mixture and the MAP law. **B:** mean
relative probability by percentile for the direct answers and for the mixture. **C:** mean TV with
95% intervals shaded (an unusable law counts as TV 1). Each arrow starts at the direct mean (dot)
and ends at the mixture or MAP mean, so its length is the paired change, reconstruction − direct.
Its paired 95% interval is in [RESULTS.md](../RESULTS.md).

## Figure S3 · Parameter Atlas (Experiment 3)

`supplementary/figures/Figure_S3.png`, written by `supplementary/figures/atlas_s3.py` (layout
from `figures/atlas.py`). As main Figure S1, with settings ranked by the TV of the weighted mixture
from Experiment 3. Each panel shows theory, the mixture and the MAP law, with both TVs above it;
the averages overlay the mixture and the MAP law. Jev's direct answers (Experiment 1) are in main
Figure S1. Settings whose mixture is unusable (none among the 1,000) would count as TV 1 and be
absent from the averages.

## Figure 4 · Grammar Construction (Experiment 4)

`supplementary/figures/Figure_4.png`, written by `supplementary/figures/fig4.py`. 50 settings
(draw 0 of each template) × 2 menu orders = 100 trajectories. Jev builds a weight program w(x) one
constructor per request from a fixed grammar: 12 operators, x, the constants 0, 1 and 2, and up to
three parameters, with at most 39 constructors. The highest-probability constructor is always
applied. Jev then answers one question per introduced parameter on a fixed logarithmic grid from
1e−8 to 1e8. Each request states the task in three sentences and includes a worked example. **A:**
that supplied demonstration, a Laplace law, which is not one of the ten families. **B:** reference
family (rows) against the form of the completed program (columns), read from the program text:
constant (no x), exponential e^{±λx}, Gaussian shape e^{±x²}, Laplace shape e^{−|x−μ|} and power
x². Code evaluates w on the template's answer choices and normalizes, not over the true support.
A program is unusable if code cannot evaluate and normalize it on the answer choices (for example,
a negative weight or a divergent normalizer). Numbers count programs;
colour is the mean TV of a cell's programs, with unusable programs scored 1; hatched cells contain
no usable program.

## Figure 5 · Shape-Group Fit (Experiment 5)

`supplementary/figures/Figure_5.png`, written by `supplementary/figures/fig5.py`. Offline analysis
of Experiment 1's answers; no new requests. Settings are grouped by the shape of the exact law:
boundary mode (the most probable value is the lowest possible value; 237 settings), symmetric hump
(|skewness| < 0.3; 389) and right-skewed hump (skewness ≥ 0.3; 264). Uniform, upper-boundary and
left-skewed laws are excluded (110). Curves are group averages of the 20-bin percentile profile of
main Figure 0C, on a log scale. **A:** the right-skewed group fitted with one weight, w × boundary +
(1 − w) × symmetric with w in [0, 1], by least squares over the 20 bins. **B:** the right-skewed
group against the fit, with the residual below. Log axes run from 1/8 to 16. Sensitivity (10 and
40 bins; leaving out one family) is in [RESULTS.md](../RESULTS.md).
