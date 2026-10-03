"""Figure 7 (Experiment 7 and its controls): distribution of Jev's answer ÷ true answer, by task (menu A).

    python -m figures.fig7
Each answer choice's probability is spread uniformly in log over its bin and placed by its ratio to the true
answer, on cells 0.05 decade wide; the two end cells hold everything beyond ×0.01 and ×100 (including the
open-ended choices). Rows: mean over the row's 20 draws. Right: probability within ×1.5 of the true answer,
and the median ratio of the answer centre (0.01 floor removed) to the true answer."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, LogNorm

from experiments import exp7, exp7c
from figures import common as cm, style as ps

CELL, SPAN = .05, 2.               # cell width and half-range, in log10 of answer ÷ true answer
LABELS = dict(RC1='a × b, plain numbers', RC2='a × b / c, plain numbers', R1='√(a × b / c), plain numbers', R2='√(a × b / c), powers of ten',
              R3='√(k_B T / m), SI units, all given', R4='√(k_B T / m), m in amu, factor given',
              R5='√(k_B T / m), m in amu, no factor', R6='√(k_B T / m), no k_B, no factor',
              R7='√(f k_B T / m), m in amu, factor given')
LOW, HIGH = .005, .5               # colour range; blank below LOW
SEQ = LinearSegmentedColormap.from_list('seq_ink', ['#f4f2ee', '#c9d3de', '#7d93ab', '#3d5670', '#172c40'])


def cells(case, q):
    """Probability per cell of log10(answer ÷ truth): [beyond low, cells..., beyond high]."""
    n = int(round(2 * SPAN / CELL))
    grid = np.linspace(-SPAN, SPAN, n + 1)
    out = np.zeros(n + 2)
    e = np.log10(case['edges']) - np.log10(case['truth'])
    out[0] += q[0]
    out[-1] += q[-1]
    for p, lo, hi in zip(q[1:-1], e[:-1], e[1:]):
        out[0] += p * np.clip((min(hi, -SPAN) - lo) / (hi - lo), 0, 1)
        out[-1] += p * np.clip((hi - max(lo, SPAN)) / (hi - lo), 0, 1)
        overlap = np.clip(np.minimum(grid[1:], hi) - np.maximum(grid[:-1], lo), 0, None) / (hi - lo)
        out[1:-1] += p * overlap
    return out


def build():
    res, ctl = cm.rows('exp7'), cm.rows('exp7c')
    cases = {c['id']: c for name in ('exp7', 'exp7c')
             for c in cm.core.read(cm.core.DATA / name / 'manifest.json')['cases']}
    rows = [x for x in res['settings'] + ctl['settings'] if x['menu'] in ('RC1', 'RC2', 'R1', 'A')]
    summary = dict(res['summary'], **ctl['summary'])
    order = exp7c.ROWS + exp7.ROWS
    n = len(order)
    fig = plt.figure(figsize=(ps.WIDTH, 4.5))
    ax = fig.add_axes((.4, .2, .37, .7))
    tab = fig.add_axes((.785, .2, .2, .7), sharey=ax)
    ncell = int(round(2 * SPAN / CELL))
    inner = np.linspace(-SPAN, SPAN, ncell + 1)
    gap = 8 * CELL
    edges = np.r_[-SPAN - gap - CELL, -SPAN - gap, inner, SPAN + gap, SPAN + gap + CELL]
    for i, row in enumerate(order):
        r = [x for x in rows if x['row'] == row]
        p = np.mean([cells(cases[x['id']], np.array(x['q'])) for x in r], axis=0)
        values = np.r_[p[0], np.nan, p[1:-1], np.nan, p[-1]]
        mesh = ax.pcolormesh(edges, [i - .5, i + .5], np.ma.masked_invalid(np.ma.masked_less(values, LOW))[None, :],
                             cmap=SEQ, norm=LogNorm(LOW, HIGH), edgecolors='none')
        s = summary[row if row in ('RC1', 'RC2', 'R1') else f'{row}A']
        tab.text(.2, i, f"{s['within']['mean']:.2f}", ha='center', va='center', fontsize=8, color=ps.INK)
        tab.text(.8, i, f"{s['centre_ratio']:.2f}", ha='center', va='center', fontsize=8, color=ps.INK)
    ticks = {f'{v:g}': np.log10(v) for v in (.1, 1, 10)}
    ticks.update({'<0.01': -SPAN - gap - CELL / 2, '>100': SPAN + gap + CELL / 2})
    ax.set_xticks(list(ticks.values()), list(ticks))
    ax.set_xlim(edges[0], edges[-1])
    ax.axvline(0, color=ps.MUTED, lw=.5, zorder=0)
    ax.set_ylim(n - .5, -.5)
    ax.set_yticks(range(n), [f'{row}  {LABELS[row]}' for row in order])
    ax.tick_params(axis='y', length=0, labelsize=7.5)
    ax.tick_params(axis='x', length=2, labelsize=8)
    for side in ('left', 'bottom'):
        ax.spines[side].set_visible(False)
    ax.set_xlabel('Answer ÷ true answer (one cell = 0.05 decade)', labelpad=3)
    tab.axis('off')
    tab.set_xlim(0, 1)
    for x, head in ((.2, 'Probability\nwithin ×1.5'), (.8, 'Centre ÷\ntrue answer')):
        tab.text(x, -.65, head, ha='center', va='bottom', fontsize=7.5, color=ps.MUTED)
    fig.text(.02, .975, "Distribution of Jev's Answer ÷ True Answer, by Task", fontsize=10, weight='bold', va='top')
    cax = fig.add_axes((.4, .06, .37, .022))
    cb = fig.colorbar(mesh, cax=cax, orientation='horizontal', ticks=[.01, .1])
    cb.ax.set_xticklabels(['0.01', '0.1'])
    cb.ax.tick_params(labelsize=7.5, length=2)
    cb.outline.set_visible(False)
    cb.set_label('Mean probability per cell over 20 draws (blank < 0.005)', fontsize=7.5)
    return fig


if __name__ == '__main__':
    ps.style()
    print(ps.save(build(), ps.OUT, 'Figure_7'))
