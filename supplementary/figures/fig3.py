"""Figure 3 (Experiment 3): autoregressive family and parameters against direct answers.

Panel A follows Figure 1's panel A: the median-mixture-TV setting per family.
Unusable mixtures count as TV 1 when ranking."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from figures import common as cm, style as ps

OUT = ps.ROOT / 'supplementary' / 'figures'

COLOR = dict(mixture=ps.COLORS['mixture'], map=ps.COLORS['map'])
DY = .35               # vertical offset of the mixture and MAP arrows from the direct dot
LABEL = dict(mixture='Mixture', map='MAP')


def build():
    e1 = {r['id']: np.array(r['q']) for r in cm.rows('exp1')['settings']}
    res = cm.rows('exp3')
    mix = {r['id']: np.array(r['mixture']) if r['mixture'] is not None else None for r in res['settings']}
    q_map = {r['id']: np.array(r['map']) if r['map'] is not None else None for r in res['settings']}
    summary = res['summary']
    fams = ps.ROW_ORDER
    pos, y, prev = {}, 0., None
    for f in fams:
        if prev is not None:
            y += 1.5 if any(f in g and prev in g for g in ps.ROW_GROUPS) else 1.95
        pos[(f, 'named')], pos[(f, 'mixture')] = y, y + 1
        y += 1
        prev = f
    fig = plt.figure(figsize=(ps.WIDTH, 10.6))
    top = fig.add_gridspec(2, 5, left=.085, right=.985, top=.93, bottom=.715, wspace=.34, hspace=.72)
    tvmix = {r['id']: r['tv_mixture'] for r in res['settings']}
    for k, f in enumerate(fams):
        ex = fig.add_subplot(top[k // 5, k % 5])
        sid = cm.median_setting(tvmix, f)
        series = [('Theory', cm.SETTINGS[sid]['expected'], ps.INK)]
        series += [(LABEL[m], d[sid], COLOR[m]) for m, d in (('mixture', mix), ('map', q_map)) if d[sid] is not None]
        cm.native_example(ex, sid, series, title=ps.NAMES[f])
        if k % 5 == 0:
            ex.set_ylabel('Probability', fontsize=7.5)
        if k == 0:
            ex.text(-.42, 1.3, 'A  Median-TV Example per Family', transform=ex.transAxes, fontsize=9.5, weight='bold')
    fig.legend(handles=[Line2D([0], [0], color=c, marker='o', ms=3, lw=1.2, label=l) for l, c in
                        (('Theory', ps.INK), ('Mixture', COLOR['mixture']), ('MAP', COLOR['map']))] +
               [Line2D([0], [0], color=ps.MUTED, marker='>', ms=4, lw=0, label='Open-ended tail choice')],
               loc='upper right', bbox_to_anchor=(.985, .975), ncol=4, frameon=False, fontsize=7.5, handlelength=1.6,
               columnspacing=1)
    gs = fig.add_gridspec(2, 2, width_ratios=[2.9, 1.8], height_ratios=[1, .025], left=.215, right=.985,
                          top=.635, bottom=.085, wspace=.06, hspace=.28)
    ax = fig.add_subplot(gs[0, 0])
    fo = fig.add_subplot(gs[0, 1], sharey=ax)
    rows = []
    for f in fams:
        ids = [i for i in e1 if cm.SETTINGS[i]['family'] == f]
        usable = [i for i in ids if mix[i] is not None]
        mesh = cm.fingerprint_row(ax, pos[(f, 'named')], cm.mean_profile(ids, e1))
        cm.fingerprint_row(ax, pos[(f, 'mixture')], cm.mean_profile(usable, mix))
        mid = pos[(f, 'named')] + .5
        ax.annotate(ps.NAMES[f], (0, mid), xycoords=ax.get_yaxis_transform(), xytext=(-40, 0),
                    textcoords='offset points', ha='right', va='center', fontsize=8.5, color=ps.INK)
        rows.append((summary['families'][f], mid))
    ally = pos[(fams[-1], 'mixture')] + 1.9
    rows.append((summary['all'], ally))
    for s, y in rows:
        for m, dy in (('mixture', -DY), ('map', DY)):
            cm.forest_arrow(fo, s['tv_direct']['mean'], s[f'tv_{m}'], y + dy, COLOR[m])
        cm.forest_dot(fo, s['tv_direct'], y, ps.COLORS['direct'])
    ax.annotate('All 1,000 settings', (0, ally), xycoords=ax.get_yaxis_transform(), xytext=(-3, 0),
                textcoords='offset points', ha='right', va='center', fontsize=8.5, weight='bold', color=ps.INK)
    ax.set_yticks(list(pos.values()), ['Direct' if m == 'named' else 'Mixture' for (_, m) in pos])
    ax.tick_params(axis='y', length=0, pad=3, labelsize=7.5)
    ax.set_ylim(ally + .8, -.7)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel('Theoretical percentile of the answer (%)', labelpad=3)
    for side in ('left', 'bottom'):
        ax.spines[side].set_visible(False)
    cm.inward_end_ticks(ax)
    box = ax.get_position()
    ps.panel_label(ax, 'B', 'Relative Probability by Percentile', x=(.025 - box.x0) / box.width)
    fo.axhline(ally - 1.05, color=ps.RULE, lw=.6)
    fo.set_xlim(0, .8)
    fo.set_xticks([0, .2, .4, .6, .8], ['0', '.2', '.4', '.6', '.8'])
    fo.set_xticks(np.arange(.1, .8, .2), minor=True)
    fo.grid(axis='x', which='both', lw=.5)
    fo.tick_params(axis='y', length=0, labelleft=False)
    fo.tick_params(axis='x', length=2)
    fo.tick_params(axis='x', which='minor', length=0)
    fo.spines['left'].set_visible(False)
    fo.set_xlabel('Mean TV, 95% CI shaded\n(0 identical, 1 disjoint)', labelpad=3)
    cm.inward_end_ticks(fo)
    ps.panel_label(fo, 'C', 'Total Variation', x=0)
    fo.legend(handles=[Line2D([0], [0], color=ps.COLORS['direct'], marker='o', lw=0, ms=5, label='Direct')] +
              [Line2D([0], [0], color=COLOR[m], lw=1.3, marker='>', ms=4, label=LABEL[m]) for m in ('mixture', 'map')],
              loc='upper left', bbox_to_anchor=(0, -.105), ncol=3, frameon=False, fontsize=7.5, handlelength=1.6,
              columnspacing=.8, handletextpad=.4)
    cm.ratio_colorbar(fig, mesh, fig.add_subplot(gs[1, 0]), 'Jev or Jev-parameter law ÷ theory (mean of 100 settings; theory = 1)')
    fig.text(.02, .005, "Mixture: the chosen family's law at every candidate parameter value, weighted by Jev's probabilities. "
             "MAP: the law at Jev's\nmost probable values. Family: Jev's top answer in Experiment 2 (the true family in "
             f"{summary['chosen_matches_true_family']:,} of 1,000). "
             '100 settings per family.', fontsize=7, color=ps.MUTED, va='bottom')
    return fig, {}


if __name__ == '__main__':
    ps.style()
    fig, _ = build()
    print(ps.save(fig, OUT, 'Figure_3'))
