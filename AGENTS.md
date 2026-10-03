# Instructions for coding agents

This repository holds the code, data and figures for the article
[Jev is Poorly Calibrated](https://maximumeffort.substack.com/p/jev-is-poorly-calibrated).
Read [README.md](README.md) first.

## Rules

1. Do not edit files in `data/` by hand. Every `manifest.json` (also in `data/exp4/*/`), every
   `raw/` folder and `data/cohort.json` are the frozen requests, Jev's saved responses and the
   cohort. `core.freeze` raises if a manifest changes, and `core.run` refuses a response whose
   request SHA-256 changed. `results.json` files and `data/audit/` are written by the analysis scripts.
2. Do not send requests to the Jev API unless the user asks. The `generate` and `run` commands of
   an experiment script can send paid requests and need `TYPESAFE_API_KEY`. Every response is
   already saved: `analyze`, `audit`, `report`, `preview` and every figure script are offline.
3. Do not type numbers into a document. `RESULTS.md`, `PROMPTS.md`, `supplementary/RESULTS.md` and
   `supplementary/PROMPTS.md` are generated. Change the generator, then run it.
4. Figures are generated. Change the figure script, run it, and look at the PNG. Only PNG files are
   tracked; the PDF and SVG copies are ignored.
5. Experiments 1, 2, 6 and 7 are in the article. Experiments 3–5 are in `supplementary/` and are
   not article results. Code in `experiments/`, `figures/` and `jev/` must not import from
   `supplementary/`; supplementary code may import main code.
6. Figure titles state what is plotted, not a conclusion.

## File map

| To change | Edit | Then run |
| --- | --- | --- |
| A scenario template, exact law or answer bins | `jev/physics.py`. This changes the frozen requests (rule 1), so ask the user first. | — |
| The scoring of Experiment N | `experiments/expN.py` (`analyze`) | `python -m experiments.expN analyze` |
| Validity checks of Experiments 1 and 6 | `experiments/audit.py` | `python -m experiments.audit` |
| A number or table in RESULTS.md | `experiments/report.py` | `python -m experiments.report` |
| The example requests in PROMPTS.md | `experiments/preview.py` | `python -m experiments.preview` |
| Figure N (N = 0, 1, 2, 6, 7) | `figures/figN.py` | `python -m figures.figN` |
| Figure 6 examples | `figures/fig6_examples.py` | `python -m figures.fig6_examples` |
| Figure S1 | `figures/atlas.py` | `python -m figures.atlas` |
| The request tables | `figures/tables.py`, `figures/table_exp7.py` | `python -m figures.tables`, `python -m figures.table_exp7` |
| Shared figure style and helpers | `figures/style.py`, `figures/common.py` | every figure script |
| Experiments 3–5 | `supplementary/` (see its README) | `python -m supplementary...` |

Use the repository's virtual environment: `.venv/bin/python`. Run commands from the repository
root, because the scripts are modules (`python -m ...`).

## Checks before a commit

- `.venv/bin/python -m unittest discover -s tests` passes.
- After you change analysis or figure code, rerun it. `git status` must show only the outputs that
  you meant to change. A PNG that you did not mean to change must stay byte-identical.
