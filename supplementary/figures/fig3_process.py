"""Figure 3 process (Experiment 3): the two requests and the code step, for one real setting.

Text is the exact request text (the repeated scenario is shortened); probabilities are Jev's saved
answers. The Gaussian questions state no formula: code applies it after the second request. (The
Maxwell, Rayleigh, Gamma and Boltzmann questions define their parameters by the density's form.)"""
import textwrap

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from experiments import exp2
from figures import common as cm, style as ps
from jev import core
from supplementary.experiments import exp3

OUT = ps.ROOT / 'supplementary' / 'figures'

SID = 'G1_d00'           # the ideal-gas Gaussian setting shown in PROMPTS.md
W, H = ps.WIDTH, 7.75     # inches; the canvas axes use inches, y downward
LEFT, RIGHT, CX = 1.5, 7.1, 4.3
STATE = dict(face='#eff0f1', edge=ps.COLORS['gray'])
QUESTION = dict(face='#dfe8f5', edge=ps.COLORS['blue'])
ANSWER = dict(face='#f8e1cf', edge=ps.COLORS['direct'])
OTHER = dict(face=ps.BG, edge=ps.RULE)
CODE = dict(face=ps.BG, edge=ps.INK)


def box(ax, x, y, w, h, kind, ls='-'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=.06', fc=kind['face'],
                                ec=kind['edge'], lw=1.1, ls=ls))


def say(ax, x, y, text, width=None, **kw):
    kw = dict(dict(fontsize=8, color=ps.INK, va='center', ha='center', linespacing=1.3), **kw)
    return ax.text(x, y, textwrap.fill(text, width) if width else text, **kw)


def arrow(ax, start, end, color=ps.INK, lw=1.):
    ax.annotate('', end, start, arrowprops=dict(arrowstyle='-|>', color=color, lw=lw, mutation_scale=8,
                                                shrinkA=0, shrinkB=0))


def inset(fig, x, y, w, h):
    a = fig.add_axes((x / W, 1 - (y + h) / H, w / W, h / H))
    a.patch.set_alpha(0)
    return a


def grid_answer(fig, x, y, w, values, weights, truth, log, ticks):
    """Jev's probability on each candidate value, as stems, with the true value dashed."""
    a = inset(fig, x, y, w, .5)
    a.vlines(values, 0, weights, color=ps.COLORS['direct'], lw=1.2, zorder=3)
    a.axvline(truth, color=ps.INK, lw=.9, ls='--', zorder=1)
    a.text(truth, 1.02, f'true {truth:,.0f}', transform=a.get_xaxis_transform(), ha='center', va='bottom',
           fontsize=7.5, color=ps.INK)
    if log:
        a.set_xscale('log')
    a.set_xlim(values[0], values[-1])
    a.set_xticks(ticks, [f'{t:,.0f}'.replace('-', '−') for t in ticks])
    a.minorticks_off()
    top = max(weights)
    a.set_ylim(0, top * 1.1)
    a.set_yticks([0, top], ['0', f'{top:.2f}'.replace('0.', '.')])
    a.tick_params(labelsize=7.5, length=2, pad=1.5)
    a.spines['left'].set_bounds(0, top)
    cm.inward_end_ticks(a)
    return a


def build():
    s = cm.SETTINGS[SID]
    case2 = next(c for c in core.read(exp2.FOLDER / 'manifest.json')['cases'] if c['id'] == SID)
    case3 = next(c for c in core.read(exp3.FOLDER / 'manifest.json')['cases'] if c['id'] == SID)
    row3 = next(r for r in cm.rows('exp3')['settings'] if r['id'] == SID)
    p_family = dict(zip(case2['menu'], core.answers(exp2.FOLDER, case2, 'family')[0]))
    assert row3['chosen'] == 'G' and row3['map_parameters']['mean'] == 0
    fig = plt.figure(figsize=(W, H))
    # The canvas axes spans only the drawn area: saving crops to it, so it sets the figure width.
    x0, x1, y0, y1 = .08, 7.11, .05, H - .05
    ax = fig.add_axes((x0 / W, 1 - y1 / H, (x1 - x0) / W, (y1 - y0) / H))
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)
    ax.axis('off')

    # Groups and row labels.
    for top, bottom, text in ((.1, 2.22, 'Request 1 (Experiment 2)'), (2.72, 5.85, 'Request 2 (Experiment 3)'),
                              (6.2, 7.65, 'Code')):
        ax.plot([.24, .24], [top, bottom], color=ps.RULE, lw=1.5, solid_capstyle='butt')
        say(ax, .14, (top + bottom) / 2, text, rotation=90, fontsize=7.5, color=ps.MUTED)
    for y, text in ((.44, 'State'), (1.19, 'Question'), (3.135, "State with\nJev's answer"),
                    (4.29, 'Dependent\nquestions'), (5.29, 'Dependent\nchoices'), (6.92, 'Law on the\nanswer bins')):
        say(ax, 1.35, y, text, ha='right', fontsize=8.5, weight='bold')
    say(ax, 1.35, 1.95, 'Choices', ha='right', fontsize=8.5, weight='bold')
    say(ax, 1.35, 2.1, "Jev's probability", ha='right', fontsize=7.5, color=ps.MUTED)

    # Request 1: the scenario and its question, then the family question and its ten options.
    box(ax, LEFT, .1, RIGHT - LEFT, .68, STATE)
    say(ax, CX, .44, case2['payload']['state'], 88)
    arrow(ax, (CX, .78), (CX, 1.02))
    box(ax, 2.1, 1.02, 4.4, .34, QUESTION)
    say(ax, CX, 1.19, case2['payload']['questions']['family']['instructions'])
    rest = [k for k in p_family if k not in 'GML']
    chips = [('G', 'Gaussian (normal)', 1.55), ('M', 'Maxwell speed', 3.05), ('L', 'Lorentzian (Cauchy)', 4.35),
             (None, f'{len(rest)} more options', 5.9)]
    for f, text, x in chips:
        chosen, w = f == 'G', 1.2 if f in ('M', None) else 1.35
        p = f"{p_family[f]:.2f}" if f else f"{max(p_family[k] for k in rest):.2f} each"
        box(ax, x, 1.8, w, .42, ANSWER if chosen else OTHER)
        say(ax, x + w / 2, 2.01, f"{text}\n{p.replace('0.', '.')}", color=ps.INK if chosen else ps.MUTED,
            weight='bold' if chosen else None, fontsize=7.5)
        arrow(ax, (CX, 1.36), (x + w / 2, 1.8), color=ps.INK if chosen else ps.RULE, lw=1.2 if chosen else .9)

    # Autoregression: Jev's top option is appended to the state of the next request.
    arrow(ax, (2.225, 2.22), (2.225, 2.72), lw=1.2)
    say(ax, 2.37, 2.47, "Jev's top option is appended to the state", ha='left', fontsize=7.5, color=ps.MUTED)
    box(ax, LEFT, 2.72, RIGHT - LEFT, .83, STATE)
    first, appended = case3['payload']['state'].split('\n')
    short = textwrap.shorten(first, 58, placeholder=' …') + ' ' + first[first.index('What is'):]
    say(ax, CX, 2.93, short, 88)
    ax.add_patch(FancyBboxPatch((LEFT + .08, 3.2), RIGHT - LEFT - .16, .24, boxstyle='round,pad=0,rounding_size=.04',
                                fc=ANSWER['face'], ec='none'))
    say(ax, CX, 3.32, appended, weight='bold')

    # Request 2: one question per native parameter of the chosen family, each on a fixed grid.
    say(ax, CX, 3.8, 'One question per native parameter of the chosen family. Both are in one request, '
        "so neither sees the other's answer.", 40, fontsize=7.5, color=ps.MUTED)
    cols = [('mean', LEFT, False, [-1200, 0, 1200], 'linear'), ('sd', 4.4, True, [10, 100, 1000], 'log-spaced')]
    for name, x, log, ticks, spacing in cols:
        w, mid = 2.7, x + 1.35
        arrow(ax, (mid, 3.55), (mid, 4.05))
        box(ax, x, 4.05, w, .48, QUESTION)
        say(ax, mid, 4.29, case3['payload']['questions'][name]['instructions'], 44)
        arrow(ax, (mid, 4.53), (mid, 4.73))
        box(ax, x, 4.73, w, 1.12, ANSWER)
        values = np.array(case3['grids'][name])
        say(ax, mid, 4.88, f'{len(values)} candidate values, {values[0]:,.0f} to {values[-1]:,.0f} m/s, '
            f'{spacing}'.replace('-1', '−1'), fontsize=7.5)
        weights = core.answers(exp3.FOLDER, case3, name)[0]
        grid_answer(fig, x + .35, 5.13, w - .55, values, weights, row3['truth'][name], log, ticks)
        arrow(ax, (mid, 5.85), (mid, 6.2))

    # Code: the family's law on the 50 answer bins of Experiment 1, from Jev's parameter answers.
    box(ax, LEFT, 6.2, RIGHT - LEFT, 1.45, CODE, ls=(0, (4, 2)))
    say(ax, 1.65, 6.52, r'$g(x;\mu,\sigma)\ \propto\ \exp\!\left[-(x-\mu)^2/2\sigma^2\right]$', ha='left',
        fontsize=9)
    say(ax, 1.65, 7.12, f'Mixture: all {len(case3["grids"]["mean"])} × {len(case3["grids"]["sd"])} (μ, σ) pairs, '
        "weighted by the product of Jev's probabilities. MAP: Jev's most probable μ and σ "
        f"(σ = {row3['map_parameters']['sd']:.0f} m/s). Both laws are summed over the 50 answer bins "
        'of Experiment 1.', 44, ha='left', fontsize=7.5)
    a = inset(fig, 4.4, 6.32, 2.55, 1.0)
    x, _ = cm.positions(s)
    a.plot(x, s['expected'], color=ps.INK, lw=1.1, label='Theory')
    a.plot(x, row3['mixture'], color=ps.COLORS['mixture'], lw=1.2, label=f"Mixture, TV {row3['tv_mixture']:.2f}")
    a.plot(x, row3['map'], color=ps.COLORS['map'], lw=1.2, ls='--', label=f"MAP, TV {row3['tv_map']:.2f}")
    a.set_xlim(-1250, 1250)
    a.set_xticks([-1200, 0, 1200], ['−1,200', '0', '1,200'])
    a.set_ylim(0, max(row3['map']) * 1.05)
    a.set_yticks([])
    a.spines['left'].set_visible(False)
    a.tick_params(labelsize=7.5, length=2, pad=1.5)
    cm.inward_end_ticks(a)
    a.set_xlabel('Velocity (m/s)', fontsize=7.5, labelpad=1.5)
    a.legend(loc='upper right', bbox_to_anchor=(1.03, 1.05), frameon=False, fontsize=7.5, handlelength=1.6,
             borderaxespad=0, labelspacing=.3)
    return fig


if __name__ == '__main__':
    ps.style()
    print(ps.save(build(), OUT, 'Figure_3_Process'))
