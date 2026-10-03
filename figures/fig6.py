"""Figure 6 (Experiment 6): distribution of Jev's answer ÷ true answer, by task.

    python -m figures.fig6            # from data/exp6/results.json
One row per task: Jev's mean probability in each answer cell, against the ratio of that cell to the true
answer (one cell = a factor 1.1), over the task's 20 draws. Right: mean probability on the true choice and
its two neighbours, and draws whose top choice is one of those three."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, LogNorm

from experiments import exp6
from figures import common as cm, style as ps

NAMES = ['Copy a stated value', 'Sum of two integers', 'Product of two decimals', '1 / x', 'ln 2 / x', '√y',
         'k_B·T, in meV', '√(k_B·T / m), formula stated', 'Mean speed, ideal gas, formula not stated',
         'Most probable speed, ideal gas, formula not stated']


SPAN = 24                  # offsets ±24 steps ≈ ×1/9.8 to ×9.8; probability further out goes in the end cells
SEQ = LinearSegmentedColormap.from_list('seq_ink', ['#f4f2ee', '#c9d3de', '#7d93ab', '#3d5670', '#172c40'])


def profile(rows):
    """Mean probability per offset from the true choice; index 0 and -1 hold everything further out."""
    m = np.zeros(2 * SPAN + 3)
    for r in rows:
        for k, v in r['offsets'].items():
            m[int(np.clip(int(k), -SPAN - 1, SPAN + 1)) + SPAN + 1] += v
    return m / len(rows)


def build(rows, summary):
    fig = plt.figure(figsize=(ps.WIDTH, 4.5))
    ax = fig.add_axes((.41, .2, .35, .69))
    tab = fig.add_axes((.765, .2, .22, .69), sharey=ax)
    n = len(NAMES)
    # Cell edges in steps; the end cells sit one step apart from the rest.
    inner = np.arange(-SPAN - .5, SPAN + 1.5)
    edges = np.r_[-SPAN - 6.5, -SPAN - 5.5, inner, SPAN + 5.5, SPAN + 6.5]
    for L in range(n):
        p = profile([r for r in rows if r['level'] == L])
        cells = np.r_[p[0], np.nan, p[1:-1], np.nan, p[-1]]
        mesh = ax.pcolormesh(edges, [L - .5, L + .5], np.ma.masked_invalid(np.ma.masked_less(cells, .01))[None, :],
                             cmap=SEQ, norm=LogNorm(.01, 1), edgecolors=ps.BG, linewidth=.4)
        s = summary[L]
        tab.text(.2, L, f"{s['close']['mean']:.2f}", ha='center', va='center', fontsize=8, color=ps.INK)
        tab.text(.8, L, f"{s['top_close']}/20", ha='center', va='center', fontsize=8, color=ps.INK)
    step = np.log(exp6.STEP)
    ticks = {f'{v:g}': np.log(v) / step for v in (.1, .2, .5, 1, 2, 5, 10)}
    ticks.update({'<0.1': -SPAN - 6, '>10': SPAN + 6})    # end cells: beyond 24.5 steps (×10.3)
    ax.set_xticks(list(ticks.values()), list(ticks))
    ax.set_xlim(edges[0], edges[-1])
    ax.set_ylim(n - .5, -.5)
    ax.set_yticks(range(n), NAMES)
    ax.tick_params(axis='y', length=0, labelsize=8)
    ax.tick_params(axis='x', length=2, labelsize=8)
    for side in ('left', 'bottom'):
        ax.spines[side].set_visible(False)
    ax.set_xlabel('Answer ÷ true answer (one cell = ×1.1)', labelpad=3)
    tab.axis('off')
    tab.set_xlim(0, 1)
    for x, head in ((.2, 'Probability,\ntrue choice ±1'), (.8, 'Top choice is\ntrue choice ±1')):
        tab.text(x, -.65, head, ha='center', va='bottom', fontsize=7.5, color=ps.MUTED)
    fig.text(.02, .975, "Distribution of Jev's Answer ÷ True Answer, by Task", fontsize=10, weight='bold', va='top')
    cax = fig.add_axes((.41, .065, .35, .022))
    cb = fig.colorbar(mesh, cax=cax, orientation='horizontal', ticks=[.01, .1, 1])
    cb.ax.set_xticklabels(['0.01', '0.1', '1'])
    cb.ax.tick_params(labelsize=7.5, length=2)
    cb.outline.set_visible(False)
    cb.set_label('Mean probability per cell over 20 draws (blank < 0.01)', fontsize=7.5)
    return fig


if __name__ == '__main__':
    ps.style()
    res = cm.rows('exp6')
    rows, summary = res['settings'], {int(k): v for k, v in res['summary'].items()}
    print(ps.save(build(rows, summary), ps.OUT, 'Figure_6'))
