"""Five Experiment 6 requests with Jev's probabilities on the choices around the true answer.

    python -m figures.fig6_examples
For each request: the task, the exact state and instructions, and the choice that holds the true answer
with its two neighbours, each with Jev's probability. Jev's top choice is added when it is not one of those."""
import textwrap

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

from figures import style as ps
from jev import core

IDS = [('L2_d03', 'Product of two decimals'), ('L5_d07', 'Square root'), ('L6_d04', 'k_B·T, in meV'),
       ('L7_d02', '√(k_B·T / m), formula stated'), ('L8_d05', 'Mean speed, ideal gas, formula not stated')]
W, TOP = ps.WIDTH, .5      # inches
MONO = 'DejaVu Sans Mono'


LINE = .2                  # inches between text lines


def build():
    cases = {c['id']: c for c in core.read(core.DATA / 'exp6/manifest.json')['cases']}
    probs = {r['id']: r['q'] for r in core.read(core.DATA / 'exp6/results.json')['settings']}
    cards = []
    for cid, task in IDS:
        c = cases[cid]
        p = c['payload']
        crit = list(p['questions']['answer']['criteria'])
        q = probs[cid]
        k = c['truth_choice']
        top = max(range(len(q)), key=q.__getitem__)
        right = [k - 1, k, k + 1] + ([None, top] if top not in (k - 1, k, k + 1) else [])
        left = ([('state', line) for line in textwrap.wrap(p['state'], 44)]
                + [('instructions', line) for line in textwrap.wrap(p['questions']['answer']['instructions'], 44)])
        rows = max(len(left) + 1, len(right))
        cards.append((task, c, crit, q, k, top, left, right, .42 + LINE * rows + .08))
    H = TOP + sum(card[-1] + .1 for card in cards)
    fig = plt.figure(figsize=(W, H))
    # The canvas axes covers only the drawn area: saving crops to it, so it sets the figure width.
    c0, c1 = .1, W - .1
    ax = fig.add_axes((c0 / W, 0, (c1 - c0) / W, 1))
    ax.set_xlim(c0, c1)
    ax.set_ylim(H, 0)
    ax.axis('off')
    ax.text(.12, .22, "Five Requests from Experiment 6, with Jev's Probability on Selected Choices", fontsize=10,
            weight='bold', va='center')
    x0, xb, bar, xn = 3.85, 5.2, 1.0, 6.62     # choice label, bar start, bar length per unit p, p (right-aligned)
    y = TOP
    for task, c, crit, q, k, top, left, right, h in cards:
        ax.add_patch(FancyBboxPatch((.12, y), W - .24, h, boxstyle='round,pad=0,rounding_size=.05',
                                    fc='#f1f0ec', ec=ps.RULE, lw=.8))
        ax.text(.25, y + .2, task, fontsize=8.5, weight='bold', va='center')
        ax.text(x0, y + .2, 'criteria (3 of 50)', fontsize=7.5, color=ps.MUTED, va='center')
        ax.text(xn, y + .2, "Jev's p", fontsize=7.5, color=ps.MUTED, va='center', ha='right')
        prev = None
        for j, (field, line) in enumerate(left):
            yy = y + .42 + LINE * j
            if field != prev:
                ax.text(.25, yy, field, fontsize=7.5, color=ps.MUTED, va='center')
            ax.text(1.05, yy, line, fontsize=7.5, family=MONO, va='center')
            prev = field
        ax.text(.25, y + .42 + LINE * len(left), f"true answer {c['truth']:.4g}", fontsize=7.5, color=ps.MUTED,
                va='center')
        for j, i in enumerate(right):
            yy = y + .42 + LINE * j
            if i is None:
                ax.text(x0 + .5, yy - .03, '⋮', fontsize=7.5, color=ps.MUTED, va='center', ha='center')
                continue
            ax.text(x0, yy, crit[i], fontsize=7.5, family=MONO, va='center', weight='bold' if i == k else None)
            ax.add_patch(Rectangle((xb, yy - .055), bar * q[i], .11, fc=ps.COLORS['direct'], lw=0))
            ax.text(xn, yy, f'{q[i]:.2f}', fontsize=7.5, family=MONO, va='center', ha='right')
            tag = 'true' if i == k else ('top' if i == top else '')
            if tag:
                ax.text(xn + .06, yy, tag, fontsize=7.5, color=ps.MUTED, va='center')
        y += h + .1
    return fig


if __name__ == '__main__':
    ps.style()
    print(ps.save(build(), ps.OUT, 'Figure_6_examples'))
