"""Figure 2 (Experiment 2): Jev's answer to the family question.

Jev's answer is its highest-probability option (Experiment 2 has no ties). Gamma is split by
shape k, because its templates differ in shape and Gamma with k = 1 is the exponential law;
the other families' templates differ only in parameters that do not change the family."""
from fractions import Fraction

import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle

from figures import common as cm, style as ps
from jev import physics as ph

KIND = dict(E3='1-D', E2='2-D', E1='3-D', E4='2 particles', E5='4 particles')   # from the template scenarios
ANSWER = '#f2b98f'
EMPTY = '#efede8'
GAP = .45                 # vertical gap before the Gamma rows


def build():
    res = cm.rows('exp2')
    assert res['summary']['ties'] == 0
    fams = ps.ROW_ORDER
    rows = [(f, None) for f in fams if f != 'E'] + [('E', t) for t in sorted(KIND, key=lambda t: ph.SHAPE[t])]
    fig = plt.figure(figsize=(ps.WIDTH, 5.9))
    gs = fig.add_gridspec(1, 2, width_ratios=[5.2, .6], left=.235, right=.97, top=.93, bottom=.2, wspace=.04)
    ax = fig.add_subplot(gs[0])
    cnt = fig.add_subplot(gs[1], sharey=ax)
    ys, labels = [], []
    for i, (f, t) in enumerate(rows):
        y = i + (GAP if t else 0)
        settings = [r for r in res['settings'] if r['family'] == f and (t is None or r['template'] == t)]
        correct = {f} | ({'X'} if t and ph.SHAPE[t] == 1 else set())
        for j, g in enumerate(fams):
            n = sum(r['top'] == [g] for r in settings)
            ax.add_patch(Rectangle((j - .46, y - .44), .92, .88, fc=ANSWER if n else EMPTY, ec='none'))
            if n:
                ax.text(j, y, str(n), ha='center', va='center', fontsize=7.5, color=ps.INK)
            if g in correct:
                ax.add_patch(Rectangle((j - .4, y - .38), .8, .76, fc='none', ec=ps.INK, lw=1.3))
        right = sum(r['top'][0] in correct for r in settings)
        cnt.text(.5, y, f'{right}/{len(settings)}', ha='center', va='center', fontsize=7.5, color=ps.INK)
        k = Fraction(ph.SHAPE[t]).limit_denominator(4) if t else None
        labels.append(f'Gamma, k = {k} ({KIND[t]})' if t else ps.NAMES[f])
        ys.append(y)
    short = dict(ps.NAMES, E='Gamma')
    ax.set_xticks(range(10), [short[g] for g in fams], rotation=40, ha='right', rotation_mode='anchor', fontsize=7.5)
    ax.set_xlabel("Jev's answer (its highest-probability option)", fontsize=8.5, labelpad=2)
    ax.set_yticks(ys, labels)
    ax.tick_params(length=0)
    ax.set_xlim(-.5, 9.5)
    ax.set_ylim(ys[-1] + .5, -.5)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_ylabel('True family of the answer', fontsize=8.5)
    ax.text(-.36, 1.03, "Jev's Answer to the Family Question", transform=ax.transAxes, fontsize=9.5, weight='bold',
            va='bottom')
    cnt.set_xlim(0, 1)
    cnt.axis('off')
    cnt.text(.5, -.7, 'Answer\ncorrect', ha='center', va='bottom', fontsize=7.5, color=ps.MUTED)
    fig.legend(handles=[Patch(fc=ANSWER, ec='none', label="Jev's answer (number of settings)"),
                        Patch(fc='none', ec=ps.INK, lw=1.3, label='Correct answer')],
               loc='lower left', bbox_to_anchor=(.235, .005), ncol=2, frameon=False, fontsize=7.5, handlelength=1.4,
               columnspacing=1.5)
    return fig, dict(labels=labels)


if __name__ == '__main__':
    ps.style()
    fig, _ = build()
    print(ps.save(fig, ps.OUT, 'Figure_2'))
