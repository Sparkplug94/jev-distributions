"""Atlases S1 (Experiment 1) and S3 (Experiment 3): best, median and worst settings per family.

Layout after the original article Figure 1: one row per family with its formula, the settings
with the lowest, median and highest TV (S1: direct answers; S3: the weighted mixture), the mean
percentile profile and the mean P-P curve, each with the middle 80% of settings shaded.

    python -m figures.atlas                          # Figure S1
    python -m supplementary.figures.atlas_s3         # Figure S3
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from figures import common as cm, style as ps
from jev import shape

FORMULA = dict(
    U=(r'$f(x)=\frac{1}{b-a}$', r'$a\leq x\leq b$'),
    G=(r'$f(x)=\frac{1}{\sigma\sqrt{2\pi}}e^{-(x-\mu)^2/(2\sigma^2)}$', r'$x\in\mathbb{R};\ \sigma>0$'),
    I=(r'$P(k)=\binom{N}{k}p^k(1-p)^{N-k}$', r'$k=0,\ldots,N$'),
    L=(r'$f(x)=\frac{\gamma}{\pi[(x-x_0)^2+\gamma^2]}$', r'$x\in\mathbb{R};\ \gamma>0$'),
    X=(r'$f(t)=\lambda e^{-\lambda t}$', r'$t\geq 0;\ \lambda>0$'),
    P=(r'$P(k)=\frac{\lambda^k e^{-\lambda}}{k!}$', r'$k=0,1,\ldots$'),
    B=(r'$P(j)=\frac{g_j e^{-E_j/kT}}{\sum_i g_i e^{-E_i/kT}}$', r'$j=0,\ldots,M-1$'),
    M=(r'$f(v)=\sqrt{\frac{2}{\pi}}\frac{v^2}{a^3}e^{-v^2/(2a^2)}$', r'$v\geq 0;\ a=\sqrt{kT/m}$'),
    R=(r'$f(r)=\frac{r}{\sigma^2}e^{-r^2/(2\sigma^2)}$', r'$r\geq 0;\ \sigma>0$'),
    E=(r'$f(E)=\frac{E^{k-1}e^{-E/\theta}}{\Gamma(k)\theta^k}$', r'$E\geq 0;\ k,\theta>0$'),
)
GRID = np.linspace(0, 1, 101)
YT, YL = [-3, -2, -1, 0, 1, 2, 3, 4], ['1/8', '1/4', '1/2', '1', '2', '4', '8', '16']


def data(experiment):
    if experiment == 'S1':
        direct = {r['id']: np.array(r['q']) for r in cm.rows('exp1')['settings']}
        tvs = {r['id']: r['tv'] for r in cm.rows('exp1')['settings']}
        return tvs, [('Direct', direct, ps.COLORS['direct'])]
    res = cm.rows('exp3')['settings']
    mix = {r['id']: np.array(r['mixture']) for r in res if r['mixture'] is not None}
    q_map = {r['id']: np.array(r['map']) for r in res if r['map'] is not None}
    tvs = {r['id']: r['tv_mixture'] for r in res}
    return tvs, [('Mixture', mix, ps.COLORS['mixture']), ('MAP', q_map, ps.COLORS['map'])]


def band(ax, x, values, color, step=True):
    lo, mid, hi = (np.quantile(values, q, axis=0) for q in (.1, .5, .9))
    mean = np.mean(values, axis=0)
    if step:
        ax.fill_between(x, np.r_[lo, lo[-1]], np.r_[hi, hi[-1]], step='post', color=color, alpha=.14, lw=0)
        ax.stairs(mean, x, color=color, lw=1.3, baseline=None)
    else:
        ax.fill_between(x, lo, hi, color=color, alpha=.14, lw=0)
        ax.plot(x, mean, color=color, lw=1.3)


def build(experiment):
    tvs, series = data(experiment)
    map_tv = {r['id']: r['tv_map'] for r in cm.rows('exp3')['settings']} if experiment == 'S3' else {}
    fams = ps.ROW_ORDER
    groups = ps.ROW_GROUPS
    height = 1.5 * len(fams) + .95 * (len(groups) - 1) + 1.5
    fig = plt.figure(figsize=(12, height))
    outer = fig.add_gridspec(len(groups), 1, height_ratios=[len(g) for g in groups], left=.02, right=.99,
                             top=1 - 1.05 / height, bottom=.45 / height, hspace=.2)
    cells = {}
    for k, g in enumerate(groups):
        inner = outer[k].subgridspec(len(g), 6, width_ratios=[.9, 1, 1, 1, 1, 1], wspace=.3, hspace=.62)
        for r, f in enumerate(g):
            cells[f] = [inner[r, c] for c in range(6)]
    rank_name = 'direct' if experiment == 'S1' else 'mixture'
    titles = [f'Best ({rank_name} TV)', f'Median ({rank_name} TV)', f'Worst ({rank_name} TV)', 'Percentile Average',
              'P–P Average']
    for row, f in enumerate(fams):
        gs_row = cells[f]
        text = fig.add_subplot(gs_row[0])
        text.axis('off')
        text.text(.98, .78, ps.NAMES[f], ha='right', va='center', fontsize=10, weight='bold', transform=text.transAxes)
        text.text(.98, .45, FORMULA[f][0], ha='right', va='center', fontsize=9, transform=text.transAxes)
        text.text(.98, .14, FORMULA[f][1], ha='right', va='center', fontsize=8, color=ps.MUTED, transform=text.transAxes)
        items = sorted((v, k) for k, v in tvs.items() if cm.SETTINGS[k]['family'] == f)
        picks = [items[0][1], items[len(items) // 2][1], items[-1][1]]
        for j, sid in enumerate(picks):
            ax = fig.add_subplot(gs_row[j + 1])
            lines = [('Theory', cm.SETTINGS[sid]['expected'], ps.INK)]
            lines += [(name, d[sid], color) for name, d, color in series if sid in d]
            cm.native_example(ax, sid, lines)
            note = f'TV {tvs[sid]:.3f}' if experiment == 'S1' else f"TV {tvs[sid]:.2f} mixture, {map_tv[sid]:.2f} MAP"
            ax.text(1, 1.02, f'{sid} · {note}', transform=ax.transAxes, ha='right', va='bottom', fontsize=7,
                    color=ps.MUTED)
            if row == 0:
                ax.set_title(titles[j], fontsize=9, pad=16, loc='left')
        ids = [k for k in tvs if cm.SETTINGS[k]['family'] == f]
        pa = fig.add_subplot(gs_row[4])
        pp = fig.add_subplot(gs_row[5])
        for name, d, color in series:
            use = [k for k in ids if k in d]
            profiles = [np.log2(np.clip(shape.profile(d[k], cm.SETTINGS[k]['expected']), 2.0 ** -3, 2.0 ** 4)) for k in use]
            band(pa, cm.EDGES, profiles, color)
            band(pp, GRID * 100, [cm.pp_curve(d[k], cm.SETTINGS[k]['expected'], GRID) for k in use], color, step=False)
        pa.axhline(0, color=ps.INK, lw=1, ls='--')
        pa.set(xlim=(0, 100), ylim=(-3, 4))
        pa.set_yticks(YT, YL)
        pa.set_xticks([0, 50, 100])
        pp.plot([0, 100], [0, 1], color=ps.INK, lw=1, ls='--')
        pp.set(xlim=(0, 100), ylim=(0, 1))
        pp.set_xticks([0, 50, 100])
        pp.set_yticks([0, .5, 1], ['0', '.5', '1'])
        for a in (pa, pp):
            a.grid(axis='y', lw=.5)
            a.tick_params(labelsize=7.5, length=2, pad=1.5)
            a.set_xlabel('Theoretical percentile (%)', fontsize=7.5, labelpad=1.5)
        pa.set_ylabel('Jev ÷ theory' if experiment == 'S1' else 'Law ÷ theory', fontsize=7.5, labelpad=1)
        pp.set_ylabel('Cumulative answer\nprobability', fontsize=7.5, labelpad=1)
        if row == 0:
            pa.set_title(titles[3], fontsize=9, pad=16, loc='left')
            pp.set_title(titles[4], fontsize=9, pad=16, loc='left')
    handles = [Line2D([0], [0], color=ps.INK, lw=1.1, marker='o', ms=3, label='Theory (dashed: flat profile, diagonal P–P)')]
    handles += [Line2D([0], [0], color=color, lw=1.3, marker='o', ms=3, label=name) for name, _, color in series]
    handles += [Rectangle((0, 0), 1, 1, color=ps.MUTED, alpha=.2, label='Middle 80% of settings'),
                Line2D([0], [0], color=ps.MUTED, marker='>', ms=4, lw=0, label='Open-ended tail choice')]
    fig.legend(handles=handles, loc='upper right', bbox_to_anchor=(.99, 1 - .42 / fig.get_figheight()), ncol=len(handles),
               frameon=False, fontsize=8, handlelength=1.6, columnspacing=1.2)
    label = 'Experiment 1 · Direct Answers' if experiment == 'S1' else 'Experiment 3 · Mixture and MAP Laws'
    fig.text(.01, 1 - .12 / fig.get_figheight(), label, fontsize=11, weight='bold', va='top')
    return fig


if __name__ == '__main__':
    ps.style()
    print('S1', ps.save(build('S1'), ps.OUT, 'Figure_S1'))
