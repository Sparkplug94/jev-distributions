"""Figure 1 (Experiment 1): calibration across the ten families."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from figures import common as cm, style as ps

def build():
    res = cm.rows('exp1')
    q = {r['id']: np.array(r['q']) for r in res['settings']}
    tvs = {r['id']: r['tv'] for r in res['settings']}
    fams = ps.ROW_ORDER
    fig = plt.figure(figsize=(ps.WIDTH, 8.3))
    top = fig.add_gridspec(2, 5, left=.085, right=.985, top=.905, bottom=.585, wspace=.34, hspace=.72)
    medians = {}
    for k, f in enumerate(fams):
        ax = fig.add_subplot(top[k // 5, k % 5])
        medians[f] = cm.median_setting(tvs, f)
        cm.native_example(ax, medians[f], [('Theory', cm.SETTINGS[medians[f]]['expected'], ps.INK),
                                           ('Jev', q[medians[f]], ps.COLORS['direct'])], title=ps.NAMES[f])
        if k % 5 == 0:
            ax.set_ylabel('Probability', fontsize=7.5)
        if k == 0:
            ax.text(-.42, 1.3, 'A  Median-TV Example per Family', transform=ax.transAxes, fontsize=9.5, weight='bold')
    handles = [Line2D([0], [0], color=ps.INK, marker='o', ms=3, lw=1.2, label='Theory'),
               Line2D([0], [0], color=ps.COLORS['direct'], marker='o', ms=3, lw=1.2, label='Jev'),
               Line2D([0], [0], color=ps.MUTED, marker='>', ms=4, lw=0, label='Open-ended tail choice')]
    fig.legend(handles=handles, loc='upper right', bbox_to_anchor=(.985, .968), ncol=3, frameon=False, fontsize=7.5,
               handlelength=1.6, columnspacing=1)
    low = fig.add_gridspec(2, 2, width_ratios=[3.2, 1.5], height_ratios=[1, .045], left=.18, right=.985, top=.475,
                           bottom=.045, wspace=.06, hspace=.36)
    pos = cm.row_positions(fams)
    overall = pos[fams[-1]] + 1.7
    ax = fig.add_subplot(low[0, 0])
    profiles = {}
    for f in fams:
        ids = [i for i in q if cm.SETTINGS[i]['family'] == f]
        profiles[f] = cm.mean_profile(ids, q)
        mesh = cm.fingerprint_row(ax, pos[f], profiles[f])
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_yticks([pos[f] for f in fams] + [overall], [ps.NAMES[f] for f in fams] + ['All 1,000 settings'])
    ax.get_yticklabels()[-1].set(weight='bold', color=ps.INK)
    ax.tick_params(axis='y', length=0, pad=4)
    ax.tick_params(axis='x', length=2)
    for side in ('left', 'bottom'):
        ax.spines[side].set_visible(False)
    ax.set_ylim(overall + .6, -.6)
    ax.set_xlabel('Theoretical percentile of the answer (%)', labelpad=3)
    cm.inward_end_ticks(ax)
    box = ax.get_position()
    ps.panel_label(ax, 'B', 'Relative Probability by Percentile', x=(.025 - box.x0) / box.width)
    tv = fig.add_subplot(low[0, 1], sharey=ax)
    summary = res['summary']
    for s, y in [(summary['families'][f], pos[f]) for f in fams] + [(summary['all'], overall)]:
        cm.forest_dot(tv, s, y, ps.COLORS['direct'])
    tv.axhline((pos[fams[-1]] + overall) / 2, color=ps.RULE, lw=.6)
    tv.set_xlim(0, .8)
    tv.set_xticks([0, .2, .4, .6, .8], ['0', '.2', '.4', '.6', '.8'])
    tv.set_xticks(np.arange(.1, .8, .2), minor=True)
    tv.grid(axis='x', which='both', lw=.5)
    tv.tick_params(axis='y', length=0, labelleft=False)
    tv.tick_params(axis='x', length=2)
    tv.tick_params(axis='x', which='minor', length=0)
    tv.spines['left'].set_visible(False)
    tv.set_xlabel('Mean TV, 95% CI shaded\n(0 identical, 1 disjoint)', labelpad=3)
    cm.inward_end_ticks(tv)
    ps.panel_label(tv, 'C', 'Total Variation', x=0)
    cm.ratio_colorbar(fig, mesh, fig.add_subplot(low[1, 0]), 'Jev ÷ theory (mean of 100 settings per family; theory = 1)')
    return fig, dict(medians=medians, profiles={f: v.tolist() for f, v in profiles.items()})


if __name__ == '__main__':
    ps.style()
    fig, data = build()
    print(ps.save(fig, ps.OUT, 'Figure_1'), data['medians'])
