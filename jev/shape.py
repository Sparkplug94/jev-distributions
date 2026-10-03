"""Percentile profiles and shape groups (Experiment 5; also used by Figures 0, 1 and 3).

A profile moves probability on the answer choices onto 20 equal bins of the true law's
cumulative probability. Height 1 everywhere means Jev matches theory. Choices with zero
theoretical probability are points on the percentile axis; their probability goes to the
bin that contains that point.
"""
import numpy as np

from jev import physics as ph

BINS = 20
EDGES = np.linspace(0, 1, BINS + 1)


def transport(p, bins=BINS):
    p = np.asarray(p, float)
    p = p / p.sum()
    right = np.cumsum(p)
    left = right - p
    edges = np.linspace(0, 1, bins + 1)
    out = np.zeros((len(p), bins))
    for j, (a, z, w) in enumerate(zip(left, right, p)):
        if w < 1e-14:
            out[j, min(np.searchsorted(edges, a, side='right') - 1, bins - 1)] = 1.
            continue
        overlap = np.clip(np.minimum(z, edges[1:]) - np.maximum(a, edges[:-1]), 0, None)
        out[j] = overlap / w
    out /= out.sum(axis=1, keepdims=True)
    return out


def profile(q, p, bins=BINS):
    """Relative probability per percentile bin (theory = 1)."""
    return (np.asarray(q, float) @ transport(p, bins)) * bins


def skewness(template, p):
    dist, kind = ph.law(template, p)
    f = template[0]
    if f in 'GL':
        return 0.
    if kind == 'levels':
        energy, probs = dist
        m = probs @ energy
        s = np.sqrt(probs @ (energy - m) ** 2)
        return float(probs @ ((energy - m) / s) ** 3) if s > 0 else 0.
    return float(dist.stats(moments='s'))


def group(template, p):
    """'boundary', 'symmetric', 'skewed', or None (Uniform, upper-boundary or left-skewed laws)."""
    f = template[0]
    if f == 'U':
        return None
    dist, kind = ph.law(template, p)
    if kind == 'levels':
        _, probs = dist
        mode = int(np.argmax(probs))
        if mode == 0:
            return 'boundary'
        if mode == len(probs) - 1:
            return None
    elif f == 'X' or (f == 'E' and dist.kwds['a'] <= 1):
        return 'boundary'
    s = skewness(template, p)
    if abs(s) < .3:
        return 'symmetric'
    return 'skewed' if s > 0 else None


def fit(boundary, symmetric, skewed):
    """One weight w in [0, 1]: skewed ~ w*boundary + (1-w)*symmetric. Returns w, fit, reduction."""
    B, S, H = (np.asarray(x, float) for x in (boundary, symmetric, skewed))
    w = float(np.clip(np.sum((H - S) * (B - S)) / np.sum((B - S) ** 2), 0, 1))
    F = w * B + (1 - w) * S
    reduction = 1 - np.sum((H - F) ** 2) / np.sum((H - 1) ** 2)
    return w, F, float(reduction)
