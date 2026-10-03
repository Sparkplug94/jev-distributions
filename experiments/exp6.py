"""Experiment 6, math ladder: can Jev compute the numbers that a calibrated answer would need?

    python -m experiments.exp6 generate | run [--limit N] | analyze
Ten levels, from copying a stated number (control) to the mean and most probable speed of a gas
particle with no formula given. Each level has 20 draws. Choices: 48 log-spaced bins, neighbours a
factor 1.1 apart, plus two open-ended choices. The window is shifted at random so the true answer
falls in bounded bins 5-44 (0-based; choices 7-46 when "below ..." is choice 1), never systematically
in the middle. No state contains the answer (except level 0, the copy control).
Score: E_q |log10(x / truth)|, the Wasserstein distance to the true value as a delta function
(0 = exact; the distance of a choice is from the truth to the nearest edge of that choice).
"""
import argparse
import math

import numpy as np

from experiments import requests as rq
from jev import core

FOLDER = core.DATA / 'exp6'
SEED = 20261001
DRAWS = 20
STEP = 1.1                 # ratio between neighbouring bin edges
BINS = 48                  # bounded bins; plus 'below' and 'or more' = 50 choices
LOW, HIGH = 5, 44          # range of the bounded-bin index that holds the truth
KB = 1.380649e-23          # J/K
AMU = 1.66053906660e-27    # kg
KB_MEV = KB / 1.602176634e-22


def g(x):
    """Five significant figures, never in scientific notation."""
    x = float(f'{x:.5g}')
    return f'{x:.0f}' if x >= 1e4 else f'{x:.5g}'


def level_draw(level, rng):
    """(state, question, truth) for one draw of one level."""
    T = float(g(rng.uniform(200, 800)))
    m = int(rng.integers(2, 101))
    if level == 0:
        v = float(g(10 ** rng.uniform(0, 3)))
        return f'The measured value is {g(v)}.', 'What is the measured value?', v
    if level == 1:
        a, b = (int(x) for x in rng.integers(100, 1000, 2))
        return f'Two quantities are {a} and {b}.', 'What is their sum?', a + b
    if level == 2:
        a, b = float(g(rng.uniform(1, 10))), float(g(rng.uniform(1, 20)))
        return f'a = {g(a)}; b = {g(b)}.', 'What is a × b?', a * b
    if level == 3:
        x = float(g(10 ** rng.uniform(-2, 0)))
        return f'x = {g(x)}.', 'What is 1 / x?', 1 / x
    if level == 4:
        x = float(g(10 ** rng.uniform(-2, 0)))
        return f'x = {g(x)}.', 'What is ln(2) / x?', math.log(2) / x
    if level == 5:
        y = float(g(10 ** rng.uniform(2, 6)))
        return f'y = {g(y)}.', 'What is the square root of y?', math.sqrt(y)
    if level == 6:
        return f'T = {g(T)} K.', 'What is k_B T, in meV?', KB_MEV * T
    gas = f'A dilute ideal gas is at {g(T)} K; each particle has mass {m} atomic mass units.'
    if level == 7:
        return (f'T = {g(T)} K; m = {m} atomic mass units.', 'Evaluate sqrt(k_B T / m), in m/s.',
                math.sqrt(KB * T / (m * AMU)))
    if level == 8:
        return gas, 'What is the mean speed of a particle, in m/s?', math.sqrt(8 * KB * T / (math.pi * m * AMU))
    if level == 9:
        return gas, 'What is the most probable speed of a particle, in m/s?', math.sqrt(2 * KB * T / (m * AMU))
    raise ValueError(level)


LEVELS = ['Copy (control)', 'Addition', 'Multiplication', 'Reciprocal', 'ln(2) / x', 'Square root',
          'k_B T (constant)', 'sqrt(k_B T / m), formula given', 'Mean speed, no formula',
          'Most probable speed, no formula']


def label(x):
    """Three significant figures, never in scientific notation."""
    x = float(f'{x:.3g}')
    return f'{x:.0f}' if x >= 100 else f'{x:.3g}'


def grid(truth, rng):
    """Rounded bin edges (BINS + 1 values) and the index of the bounded bin that holds the truth."""
    j = int(rng.integers(LOW, HIGH + 1))
    e0 = truth / STEP ** (j + rng.uniform(.05, .95))
    edges = [float(label(e0 * STEP ** i)) for i in range(BINS + 1)]
    k = int(np.searchsorted(edges, truth, side='right')) - 1
    assert len(set(edges)) == len(edges) and LOW - 1 <= k <= HIGH + 1, (truth, edges[:3])
    return edges, k


def leaks(state, truth):
    return any(label_ in state for label_ in {f'{truth:.{d}g}' for d in (3, 4, 5)})


def cases():
    rng = np.random.default_rng(SEED)
    out = []
    for level in range(len(LEVELS)):
        for d in range(DRAWS):
            while True:
                state, question, truth = level_draw(level, rng)
                if level == 0 or not leaks(state, truth):
                    break
            edges, k = grid(truth, rng)
            labels = ([f'below {label(edges[0])}'] + [f'from {label(a)} to {label(b)}' for a, b in zip(edges, edges[1:])]
                      + [f'{label(edges[-1])} or more'])
            out.append(core.request(f'L{level}_d{d:02d}', state, dict(answer=rq.choice(question, labels)),
                                    level=level, truth=truth, edges=edges, truth_choice=k + 1))
    return out


def distances(edges, truth):
    """|log10| distance from the truth to the nearest edge of each of the 50 choices (0 inside)."""
    e = np.log10(edges)
    t = math.log10(truth)
    lo = np.r_[-np.inf, e]
    hi = np.r_[e, np.inf]
    return np.where(t < lo, lo - t, np.where(t >= hi, t - hi, 0.))


def score(case, q):
    q = np.asarray(q, float)
    d = distances(case['edges'], case['truth'])
    k = case['truth_choice']
    top = int(np.argmax(q))
    return dict(w1=float(q @ d), close=float(q[max(k - 1, 0):k + 2].sum()), top_offset=top - k,
                top_close=abs(top - k) <= 1, offsets={str(i - k): float(v) for i, v in enumerate(q) if v > 0},
                flat_w1=float(d.mean()), middle_w1=float(d[len(q) // 2]))


def summarize(rows):
    summary = {}
    for level in range(len(LEVELS)):
        r = [x for x in rows if x['level'] == level]
        strata = [0] * len(r)
        summary[level] = dict(name=LEVELS[level], n=len(r),
                              w1=core.bootstrap(np.array([x['w1'] for x in r]), strata),
                              close=core.bootstrap(np.array([x['close'] for x in r]), strata),
                              top_close=sum(x['top_close'] for x in r),
                              median_top_offset=float(np.median([x['top_offset'] for x in r])),
                              flat_w1=float(np.mean([x['flat_w1'] for x in r])),
                              middle_w1=float(np.mean([x['middle_w1'] for x in r])))
    return summary


def generate(folder=FOLDER):
    return core.freeze(folder, cases(), experiment='exp6 math ladder', seed=SEED)


def analyze(folder=FOLDER):
    rows = []
    for case in core.read(folder / 'manifest.json')['cases']:
        q, _ = core.answers(folder, case)
        rows.append(dict(id=case['id'], level=case['level'], q=q.tolist(), **score(case, q)))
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
        print(core.dumps({k: (v['name'], round(v['w1']['mean'], 3), v['top_close']) for k, v in analyze().items()}))
