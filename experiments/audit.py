"""Validity checks of Experiments 1 and 6 (offline; no requests).

    python -m experiments.audit
Writes data/audit/results.json. The classifications below are judgments made by reading each template in
jev/physics.py; they are recorded here so that every number derived from them can be reproduced.

CENTRE: how the scenario gives the centre (median) of the answer.
  written  - the value is in the text, or is 0 by a stated symmetry (e.g. 'no bulk flow'; a stated half-life)
  one_step - one arithmetic step on stated numbers (a midpoint, N·p, r·w, 1/r, h/N)
  physics  - needs a physical relation (sqrt(kT/m), sqrt(2Dt), 1 - 2^(-t/h), kT)
  levels   - discrete Boltzmann levels (the median is usually the lowest or second level)
The Experiment 3 check is in supplementary/experiments/audit_exp3.py.
"""
import numpy as np

from jev import core
from figures import common as cm

FOLDER = core.DATA / 'audit'
CENTRE = {**{t: 'written' for t in ('G1', 'G2', 'G3', 'G4', 'G5', 'L1', 'L2', 'L3', 'L4', 'L5', 'X1', 'X2')},
          **{t: 'one_step' for t in ('U1', 'U2', 'U3', 'U4', 'U5', 'I1', 'I3', 'I4', 'I5', 'P1', 'P2', 'P3', 'P4',
                                     'P5', 'X3', 'X4', 'X5')},
          **{t: 'physics' for t in ('I2', 'M1', 'M2', 'M3', 'M4', 'M5', 'R1', 'R2', 'R3', 'R4', 'R5', 'E1', 'E2',
                                    'E3', 'E4', 'E5')},
          **{t: 'levels' for t in ('B1', 'B2', 'B3', 'B4', 'B5')}}


def exp1_centres():
    """Per template: share of draws whose top choice is within one choice of the true median; the median
    theoretical percentile of the top choice; whether the menu is symmetric about the true centre."""
    by = {}
    for r in cm.rows('exp1')['settings']:
        by.setdefault(cm.SETTINGS[r['id']]['template'], []).append(r)
    out = {}
    for t, rows in sorted(by.items()):
        hit, pct, mid = [], [], []
        for r in rows:
            q, e = np.array(r['q']), np.array(cm.SETTINGS[r['id']]['expected'])
            k = int(np.argmax(q))
            F = np.cumsum(e)
            hit.append(abs(k - int(np.searchsorted(F, .5))) <= 1)
            pct.append(100 * (F[k] - e[k] / 2))
            mid.append(abs(k - (len(q) - 1) / 2) <= 1)
        out[t] = dict(centre=CENTRE[t], spike_at_median=float(np.mean(hit)), spike_percentile=float(np.median(pct)),
                      spike_at_menu_middle=float(np.mean(mid)))
    groups = {g: dict(templates=sorted(t for t in out if out[t]['centre'] == g),
                      spike_at_median=float(np.mean([out[t]['spike_at_median'] for t in out if out[t]['centre'] == g])))
              for g in ('written', 'one_step', 'physics', 'levels')}
    return out, groups


def flat_guess():
    """TV of a flat answer over each template's choices, against Jev's Experiment 1 TV, per family."""
    res = cm.rows('exp1')['settings']
    fams = sorted({cm.SETTINGS[r['id']]['family'] for r in res})
    out = {}
    for f in fams:
        rows = [r for r in res if cm.SETTINGS[r['id']]['family'] == f]
        flat = [core.tv(np.full(len(r['q']), 1 / len(r['q'])), cm.SETTINGS[r['id']]['expected']) for r in rows]
        out[f] = dict(jev=float(np.mean([r['tv'] for r in rows])), flat=float(np.mean(flat)))
    out['all'] = dict(jev=float(np.mean([v['jev'] for v in out.values()])),
                      flat=float(np.mean([v['flat'] for v in out.values()])))
    return out


def exp6_menu():
    """Experiment 6: regression of the answer centre (log10, 0.01 floor removed, bounded bins) on log10 truth
    and log10 window centre, per task."""
    cases = {c['id']: c for c in core.read(core.DATA / 'exp6/manifest.json')['cases']}
    rows = core.read(core.DATA / 'exp6/results.json')['settings']
    out = {}
    for level in sorted({r['level'] for r in rows}):
        lt, lw, la = [], [], []
        for r in (x for x in rows if x['level'] == level):
            c = cases[r['id']]
            e = np.log10(c['edges'])
            w = np.clip(np.array(r['q'])[1:-1] - .01, 0, None)
            la.append(w @ ((e[:-1] + e[1:]) / 2) / w.sum())
            lt.append(np.log10(c['truth']))
            lw.append((e[0] + e[-1]) / 2)
        X = np.c_[np.ones(len(lt)), lt, lw]
        beta, *_ = np.linalg.lstsq(X, la, rcond=None)
        res = np.array(la) - X @ beta
        se = np.sqrt(np.diag(res @ res / (len(lt) - 3) * np.linalg.inv(X.T @ X)))
        out[level] = dict(truth_weight=float(beta[1]), truth_se=float(se[1]), window_weight=float(beta[2]),
                          window_se=float(se[2]))
    return out


def main():
    templates, groups = exp1_centres()
    result = dict(exp1_centres=templates, exp1_centre_groups=groups, flat_guess=flat_guess(), exp6_menu=exp6_menu())
    core.write_json(FOLDER / 'results.json', result)
    return result


if __name__ == '__main__':
    r = main()
    print(core.dumps(dict(groups=r['exp1_centre_groups'], flat=r['flat_guess']['all'])))
