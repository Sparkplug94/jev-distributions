"""Experiment 7, failure analysis: which step of sqrt(k_B T / m) does Jev fail?

    python -m experiments.exp7 generate | run [--limit N] | analyze
Rows change one factor at a time, from a plain 3-operation chain (R1) to Experiment 6's failed level 7
(R6), plus a row that tests whether the stated formula is used at all (R7). 20 draws per row; R3-R7 use
the same (T, m) per draw index, so rows are paired. Menus are fixed per row (they never depend on the
draw): 38 log-spaced bins plus two open-ended choices. R3-R7 are sent twice, with menu A and with menu B
(menu A shifted up half a decade), to measure how far Jev's answer follows the menu.
Scoring removes Jev's 0.01 floor (0.01 per choice) before computing an answer centre.
"""
import argparse
import math

import numpy as np

from experiments import requests as rq
from jev import core

FOLDER = core.DATA / 'exp7'
SEED = 20261002
DRAWS = 20
BINS = 38                       # bounded bins; plus 'below' and 'or more' = 40 choices
KB = 1.380649e-23
AMU = 1.66053906660e-27
MENUS = {'R1': (1., 300.), 'A': (10 ** -.6, 10 ** 5.4), 'B': (10 ** -.1, 10 ** 5.9)}
ROWS = ['R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7']
NAMES = dict(R1='√(a × b / c), plain numbers', R2='√(a × b / c), powers of ten',
             R3='√(k_B × T / m), SI units, all values given',
             R4='√(k_B × T / m), m in atomic mass units, conversion given',
             R5='√(k_B × T / m), m in atomic mass units, conversion not given',
             R6='√(k_B × T / m), k_B and conversion not given',
             R7='√(f × k_B × T / m), m in atomic mass units, conversion given')
AVOID_M = (2, 4, 28, 32, 40, 44)          # memorised molecular masses (amu); avoided within ±2%
AVOID_T = (273, 293, 298, 300)             # avoided within ±1%


def plain(x, digits=5):
    """Significant figures, never in scientific notation."""
    x = float(f'{x:.{digits}g}')
    return f'{x:.0f}' if abs(x) >= 10 ** (digits - 1) else f'{x:.{digits}g}'


def sci(x, digits=5):
    """Normalized scientific notation in ASCII: '6.6422 × 10^-26'."""
    e = math.floor(math.log10(x))
    mant = float(f'{x / 10 ** e:.{digits}g}')
    if mant >= 10:
        mant, e = mant / 10, e + 1
    return f'{mant:.{digits}g} × 10^{e}', mant * 10. ** e


def loguni(rng, lo, hi):
    return 10 ** rng.uniform(math.log10(lo), math.log10(hi))


def physical_draws(rng):
    """(T, m in amu, f) per draw index, shared by R3-R7. Stratified on the answer: draw d targets a
    different twentieth of log10 sqrt(k_B T / m) over 80-2400 m/s; T is stratified separately (100-1000 K)
    and m is solved from both, then kept within 1-200 amu. f is stratified over 0.01-100."""
    strata = [rng.permutation(DRAWS) for _ in range(3)]
    lo, hi = math.log10(80), math.log10(2400)
    out = []
    for d in range(DRAWS):
        while True:
            v = 10 ** (lo + (hi - lo) * (strata[0][d] + rng.uniform()) / DRAWS)
            # T range for which m = k_B T / (v^2 amu) stays within 1-200 amu
            t_lo = max(100., v ** 2 * AMU * 1 / KB)
            t_hi = min(1000., v ** 2 * AMU * 200 / KB)
            u = (strata[1][d] + rng.uniform()) / DRAWS
            T = float(plain(10 ** (math.log10(t_lo) + (math.log10(t_hi) - math.log10(t_lo)) * u)))
            m = float(plain(KB * T / (v ** 2 * AMU), 4))
            f = float(plain(10 ** (-2 + 4 * (strata[2][d] + rng.uniform()) / DRAWS), 3))
            if not 1 <= m <= 200:
                continue
            if min(abs(m / x - 1) for x in AVOID_M) < .02 or min(abs(T / x - 1) for x in AVOID_T) < .01:
                continue
            states = [row_draw(row, 0, None, [(T, m, f)]) for row in ROWS[2:]]
            if not any(leaks(state, truth) for state, _, truth, _ in states):
                break
        out.append((T, m, f))
    return out


def row_draw(row, d, rng, phys):
    """(state, question, truth, extra) for one draw of one row."""
    if row in ('R1', 'R2'):
        a, b, c = loguni(rng, 1, 10), loguni(rng, 100, 1000), loguni(rng, 1, 10)
        a, b, c = (float(plain(v)) for v in (a, b, c))
        if row == 'R1':
            return f'a = {plain(a)}; b = {plain(b)}; c = {plain(c)}.', 'Evaluate sqrt(a × b / c).', \
                math.sqrt(a * b / c), {}
        p, q = int(rng.integers(-24, -21)), int(rng.integers(-27, -24))
        sa, va = sci(a * 10. ** p)
        sc, vc = sci(c * 10. ** q)
        return f'a = {sa}; b = {plain(b)}; c = {sc}.', 'Evaluate sqrt(a × b / c).', math.sqrt(va * b / vc), {}
    T, m, f = phys[d]
    kb = 'k_B = 1.380649 × 10^-23 J/K'
    if row == 'R3':
        sm, vm = sci(m * AMU)
        return f'{kb}; T = {plain(T)} K; m = {sm} kg.', 'Evaluate sqrt(k_B × T / m), in m/s.', \
            math.sqrt(KB * T / vm), {}
    amu = f'm = {plain(m, 4)} atomic mass units'
    conv = '1 atomic mass unit = 1.66054 × 10^-27 kg'
    truth = math.sqrt(KB * T / (m * AMU))
    q = 'Evaluate sqrt(k_B × T / m), in m/s.'
    if row == 'R4':
        return f'{kb}; T = {plain(T)} K; {amu}; {conv}.', q, truth, {}
    if row == 'R5':
        return f'{kb}; T = {plain(T)} K; {amu}.', q, truth, {}
    if row == 'R6':
        return f'T = {plain(T)} K; {amu}.', q, truth, {}
    if row == 'R7':
        return (f'{kb}; T = {plain(T)} K; {amu}; {conv}; f = {plain(f, 3)}.',
                'Evaluate sqrt(f × k_B × T / m), in m/s.', math.sqrt(f) * truth, dict(f=f))
    raise ValueError(row)


def label(x):
    """Three significant figures, never in scientific notation."""
    x = float(f'{x:.3g}')
    return f'{x:.0f}' if x >= 100 else f'{x:.3g}'


def menu_edges(name):
    lo, hi = MENUS[name]
    edges = [float(label(v)) for v in np.geomspace(lo, hi, BINS + 1)]
    assert len(set(edges)) == len(edges)
    return edges


def labels(edges):
    return ([f'below {label(edges[0])}'] + [f'from {label(a)} to {label(b)}' for a, b in zip(edges, edges[1:])]
            + [f'{label(edges[-1])} or more'])


def leaks(state, truth):
    return any(s in state for s in {f'{truth:.{d}g}' for d in (3, 4, 5)})


def cases():
    rng = np.random.default_rng(SEED)
    phys = physical_draws(rng)
    out = []
    for row in ROWS:
        menus = ['R1'] if row == 'R1' else (['A'] if row == 'R2' else ['A', 'B'])
        for d in range(DRAWS):
            while True:
                state, question, truth, extra = row_draw(row, d, rng, phys)
                if not leaks(state, truth):
                    break
                assert row in ('R1', 'R2'), (row, d)      # physical draws are fixed per index
            for menu in menus:
                edges = menu_edges(menu)
                k = int(np.searchsorted(edges, truth, side='right'))    # choice index (0 = 'below')
                out.append(core.request(f'{row}{menu if row != "R1" else ""}_d{d:02d}', state,
                                        dict(answer=rq.choice(question, labels(edges))), row=row, menu=menu,
                                        draw=d, truth=truth, edges=edges, truth_choice=k, **extra))
    return out


def spread(edges, q, floor=.01):
    """Log10 centre of Jev's answer over the bounded bins, after removing the floor."""
    e = np.log10(edges)
    w = np.clip(np.asarray(q)[1:-1] - floor, 0, None)
    return float(w @ ((e[:-1] + e[1:]) / 2) / w.sum()) if w.sum() > 0 else float('nan')


def within(edges, q, truth, factor=1.5):
    """Probability within ×factor of the truth, each bounded bin spread uniformly in log."""
    e = np.log10(edges)
    lo, hi = math.log10(truth / factor), math.log10(truth * factor)
    frac = np.clip((np.minimum(e[1:], hi) - np.maximum(e[:-1], lo)) / (e[1:] - e[:-1]), 0, 1)
    return float(np.asarray(q)[1:-1] @ frac)


def score(case, q):
    q = np.asarray(q, float)
    c = spread(case['edges'], q)
    top = int(np.argmax(q))
    return dict(centre_ratio=10 ** (c - math.log10(case['truth'])), within=within(case['edges'], q, case['truth']),
                open_mass=float(q[0] + q[-1]), top_ratio=(math.sqrt(case['edges'][top - 1] * case['edges'][top])
                                                         / case['truth']) if 0 < top < len(q) - 1 else None,
                top_p=float(q.max()))


def summarize(rows):
    out = {}
    for row in ROWS:
        for menu in sorted({r['menu'] for r in rows if r['row'] == row}):
            r = [x for x in rows if x['row'] == row and x['menu'] == menu]
            logc = np.log10([x['centre_ratio'] for x in r])
            s = dict(n=len(r), within=core.bootstrap(np.array([x['within'] for x in r]), [0] * len(r)),
                     centre_ratio=float(10 ** np.median(logc)),
                     centre_log=core.bootstrap(logc, [0] * len(r)),
                     open_mass=float(np.mean([x['open_mass'] for x in r])),
                     top_p=float(np.median([x['top_p'] for x in r])))
            if row == 'R7':
                lf = np.log10([x['f'] for x in r])
                la = np.log10([x['centre_ratio'] * x['truth'] for x in r])
                lt = np.log10([x['truth'] / math.sqrt(x['f']) for x in r])
                X = np.c_[np.ones(len(r)), lf, lt]
                beta = np.linalg.lstsq(X, la, rcond=None)[0]
                boots = []
                rng = np.random.default_rng(core.BOOT_SEED)
                for _ in range(core.BOOT_N):
                    i = rng.integers(0, len(r), len(r))
                    boots.append(np.linalg.lstsq(X[i], la[i], rcond=None)[0][1])
                s['slope_log_f'] = dict(mean=float(beta[1]), lower=float(np.quantile(boots, .025)),
                                        upper=float(np.quantile(boots, .975)))
            out[f'{row}{menu if row not in ("R1",) else ""}'] = s
        if row not in ('R1', 'R2'):
            a = {x['draw']: x for x in rows if x['row'] == row and x['menu'] == 'A'}
            b = {x['draw']: x for x in rows if x['row'] == row and x['menu'] == 'B'}
            diff = np.array([math.log10(b[d]['centre_ratio'] / a[d]['centre_ratio']) for d in a if d in b])
            out[f'{row}_menu_shift'] = dict(shift_log10=.5, centre_shift=core.bootstrap(diff, [0] * len(diff)))
    return out


def generate(folder=FOLDER):
    return core.freeze(folder, cases(), experiment='exp7 failure analysis', seed=SEED)


def analyze(folder=FOLDER):
    rows = []
    for case in core.read(folder / 'manifest.json')['cases']:
        q, _ = core.answers(folder, case)
        rows.append(dict(id=case['id'], row=case['row'], menu=case['menu'], draw=case['draw'], truth=case['truth'],
                         f=case.get('f'), q=q.tolist(), **score(case, q)))
    summary = summarize(rows)
    core.write_json(folder / 'results.json', dict(summary=summary, settings=rows))
    return summary


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('command', choices=['generate', 'run', 'analyze'])
    ap.add_argument('--limit', type=int)
    a = ap.parse_args()
    if a.command == 'generate':
        print(len(generate()['cases']), 'requests frozen')
    elif a.command == 'run':
        core.run(FOLDER, limit=a.limit)
    else:
        s = analyze()
        for k, v in s.items():
            print(k, {kk: (round(vv['mean'], 3) if isinstance(vv, dict) and 'mean' in vv else vv) for kk, vv in v.items()})
