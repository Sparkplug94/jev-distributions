"""Figure 5 (Experiment 5): group-average profiles and the one-weight fit."""
import textwrap

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from figures import common as cm, style as ps

OUT = ps.ROOT / 'supplementary' / 'figures'

C_FIT = '#3d5670'
SHORT = dict(E='Gamma', P='Poisson', G='Gaussian', M='Maxwell', R='Rayleigh', U='Uniform', X='Exponential',
             B='Boltzmann', I='Binomial', L='Lorentzian')
YT = [-3, -2, -1, 0, 1, 2, 3, 4]
YL = ['1/8', '1/4', '1/2', '1', '2', '4', '8', '16']


def members(group):
    fams = sorted(group['families'].items(), key=lambda kv: -kv[1])
    return ', '.join(f'{SHORT[f]} {n}' for f, n in fams)


def log2(d):
    return np.log2(np.clip(np.asarray(d, float), 2.0 ** -3, 2.0 ** 4))


def build():
    r = cm.rows('exp5')
    g = r['groups']
    B, S, H = (np.array(g[k]['mean_profile']) for k in ('boundary', 'symmetric', 'skewed'))
    F, W = np.array(r['fitted_profile']), r['boundary_weight']
    unclipped = float(np.sum((H - S) * (B - S)) / np.sum((B - S) ** 2))
    X = cm.EDGES
    fig = plt.figure(figsize=(ps.WIDTH, 6.1))
    top = fig.add_gridspec(1, 5, width_ratios=[1, .2, 1, .2, 1], left=.09, right=.985, top=.79, bottom=.555, wspace=.08)
    parts = [(B, 'Boundary Mode', members(g['boundary']), ps.COLORS['direct']),
             (S, 'Symmetric Hump', members(g['symmetric']), ps.COLORS['direct']),
             (F, 'Fitted Combination', f'{W:.2f} × boundary + {1 - W:.2f} × symmetric', C_FIT)]
    axes = []
    for k, (d, title, sub, color) in enumerate(parts):
        ax = fig.add_subplot(top[2 * k], sharey=axes[0] if axes else None)
        ax.stairs(log2(d), X, color=color, lw=1.5, baseline=None)
        ax.axhline(0, color=ps.INK, lw=1.1, ls='--')
        ax.set_xlim(0, 100)
        ax.set_ylim(-3, 4)
        ax.set_xticks([0, 50, 100])
        ax.set_yticks(YT, YL)
        ax.grid(axis='y', lw=.5)
        ax.tick_params(length=2, labelsize=7.5)
        ax.set_title(title, fontsize=8.5, pad=22)
        ax.text(0, 1.02, textwrap.fill(sub, 38), transform=ax.transAxes, fontsize=6.8, color=ps.MUTED, va='bottom')
        ax.set_xlabel('Percentile (%)', fontsize=8)
        cm.inward_end_ticks(ax)
        axes.append(ax)
    axes[0].set_ylabel('Jev ÷ theory', fontsize=8)
    for k, txt in enumerate([f'× {W:.2f}\n+', f'× {1 - W:.2f}\n=']):
        op = fig.add_subplot(top[2 * k + 1])
        op.axis('off')
        op.text(.5, .55, txt, fontsize=9.5, weight='bold', ha='center', va='center', color=ps.INK, linespacing=1.6)
    for ax in axes[1:]:
        ax.tick_params(labelleft=False)
    fig.text(.09, .965, 'A  Constrained Least-Squares Fit', fontsize=9.5, weight='bold')
    fig.text(.09, .93, f'w × boundary + (1 − w) × symmetric, w in [0, 1]; fitted w = {W:.2f} (the bound; '
             f'unconstrained {unclipped:.2f}); 20 percentile bins.', fontsize=7.5, color=ps.MUTED)
    handles = [Line2D([0], [0], color=ps.COLORS['direct'], lw=1.5, label='Jev, group average'),
               Line2D([0], [0], color=C_FIT, lw=1.5, label='Fitted combination'),
               Line2D([0], [0], color=ps.INK, lw=1.1, ls='--', label='Theory')]
    fig.legend(handles=handles, loc='upper left', bbox_to_anchor=(.085, .915), ncol=3, frameon=False, fontsize=7.5,
               handlelength=1.6, columnspacing=1.2)
    low = fig.add_gridspec(2, 1, height_ratios=[1, .42], left=.09, right=.985, top=.425, bottom=.075, hspace=.12)
    ov = fig.add_subplot(low[0])
    ov.stairs(log2(H), X, color=ps.COLORS['direct'], lw=1.6, baseline=None)
    ov.stairs(log2(F), X, color=C_FIT, lw=1.4, baseline=None)
    ov.axhline(0, color=ps.INK, lw=1.1, ls='--')
    ov.set_xlim(0, 100)
    ov.set_ylim(-3, 4)
    ov.set_yticks(YT, YL)
    ov.grid(axis='y', lw=.5)
    ov.tick_params(labelbottom=False, length=2)
    ov.set_ylabel('Jev ÷ theory', fontsize=8)
    ps.panel_label(ov, 'B', 'Skewed Hump vs. Fit', x=0, y=1.04)
    ov.text(1, 1.04, members(g['skewed']), transform=ov.transAxes, ha='right', va='bottom', fontsize=7.5, color=ps.MUTED)
    rs = fig.add_subplot(low[1], sharex=ov)
    res = H - F
    rs.bar(X[:-1], res, width=5, align='edge', color=np.where(res > 0, '#9aa6b2', '#c4ccd3'), lw=0)
    rs.axhline(0, color=ps.INK, lw=.9)
    lim = float(np.ceil(np.abs(res).max()))
    rs.set_ylim(-lim, lim)
    rs.set_yticks([-lim, 0, lim], [f'−{lim:g}', '0', f'{lim:g}'])
    rs.set_xlim(0, 100)
    rs.set_xticks([0, 25, 50, 75, 100])
    rs.grid(axis='y', lw=.5)
    rs.tick_params(length=2)
    rs.set_ylabel('Observed\n− fit', fontsize=8)
    rs.set_xlabel('Theoretical percentile of the answer (%)')
    return fig, dict(w=W, unclipped=unclipped, reduction=r['reduction'])


if __name__ == '__main__':
    ps.style()
    fig, data = build()
    print(ps.save(fig, OUT, 'Figure_5'), data)
