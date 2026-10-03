"""Figure 0 (Experiment 1): one request end to end.

Setting G1_d00 (draw 0 of the Gaussian velocity template G1), fixed before any score was seen.
"""
import textwrap

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from figures import common as cm, style as ps
from jev import core, physics as ph, shape

CASE = 'G1_d00'


def build():
    s = cm.SETTINGS[CASE]
    r = {x['id']: x for x in cm.rows('exp1')['settings']}[CASE]
    p, q = np.array(s['expected']), np.array(r['q'])
    tv = core.tv(q, p)
    payload = next(c for c in core.read(core.DATA / 'exp1/manifest.json')['cases'] if c['id'] == CASE)['payload']
    fig = plt.figure(figsize=(ps.WIDTH, 7.6))

    fig.text(.02, .975, 'A  Example Query', fontsize=9.5, weight='bold')
    box = fig.add_axes((.02, .79, .96, .165))
    box.axis('off')
    box.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle='round,pad=0,rounding_size=.02', fc='white', ec=ps.RULE,
                                 lw=.8, transform=box.transAxes))
    labels = s['labels']
    lines = [('State', payload['state']), ('Instructions', payload['questions']['answer']['instructions']),
             (f'Choices ({len(labels)})', f'{labels[0]}  ·  {labels[1]}  ·  …  ·  {labels[-2]}  ·  {labels[-1]}')]
    y = .9
    for label, text in lines:
        wrapped = textwrap.fill(text, 100)
        box.text(.015, y, label, fontsize=7.5, color=ps.MUTED, weight='bold', va='top', transform=box.transAxes)
        box.text(.18, y, wrapped, fontsize=7.5, color=ps.INK, va='top', transform=box.transAxes, linespacing=1.25)
        y -= .1 * wrapped.count('\n') + .26

    ax = fig.add_axes((.1, .47, .88, .2))
    x = np.arange(len(p))
    ax.bar(x, p, width=.8, color='none', edgecolor=ps.INK, lw=.8, ls='--', label='Theory', zorder=3)
    ax.bar(x, np.minimum(p, q), width=.8, color=ps.COLORS['direct'], alpha=.35, lw=0, zorder=2, label='Jev probability')
    ax.bar(x, np.clip(q - p, 0, None), bottom=p, width=.8, color=ps.COLORS['direct'], lw=0, zorder=2,
           label='Jev probability above theory')
    ax.plot([], [], ' ', label=f'TV = {tv:.2f} = total dark-orange mass')
    e = ph.edges(s['template'])
    ticks = [0, 9, 17, 25, 33, 41, 49]
    ax.set_xticks(ticks, ['< −1200' if i == 0 else '≥ 1200' if i == 49 else f'{e[i]:.0f}' for i in ticks], fontsize=7)
    ax.set_xlim(-.7, len(p) - .3)
    ax.set_ylim(0, max(q.max(), p.max()) * 1.12)
    ax.grid(axis='y', lw=.5)
    ax.set_ylabel('Probability')
    ax.set_xlabel('Answer choice: lower edge of the velocity bin (m/s)')
    ax.tick_params(length=2)
    ax.legend(loc='upper right', frameon=False, fontsize=7.5, handlelength=1.4)
    ps.panel_label(ax, 'B', 'Jev Response vs. Theory', x=-.09, y=1.05)

    cx = fig.add_axes((.1, .16, .88, .19))
    prof = shape.profile(q, p)
    ext = np.r_[prof, prof[-1]]
    cx.fill_between(cm.EDGES, ext, 1, where=ext >= 1, step='post', color=ps.COLORS['direct'], alpha=.35, lw=0)
    cx.fill_between(cm.EDGES, ext, 1, where=ext <= 1, step='post', color=ps.COLORS['blue'], alpha=.25, lw=0)
    cx.stairs(prof, cm.EDGES, color=ps.COLORS['direct'], lw=1.6, baseline=None)
    cx.axhline(1, color=ps.INK, ls='--', lw=1.1)
    cx.set_xlim(0, 100)
    cx.set_ylim(0, max(prof.max() * 1.1, 2))
    cx.set_xticks([0, 25, 50, 75, 100])
    cx.tick_params(labelbottom=False, length=2)
    cx.grid(axis='y', lw=.5)
    cx.set_ylabel('Jev ÷ theory')
    ps.panel_label(cx, 'C', 'Relative Probability by Percentile', x=-.09, y=1.05)
    strip = fig.add_axes((.1, .11, .88, .03), sharex=cx)
    mesh = cm.fingerprint_row(strip, .5, prof)
    strip.set_ylim(0, 1)
    strip.set_yticks([])
    strip.tick_params(length=2)
    for side in ('left', 'bottom'):
        strip.spines[side].set_visible(False)
    strip.set_xlabel('Theoretical percentile of the answer (%)', labelpad=2)
    cb = cm.ratio_colorbar(fig, mesh, fig.add_axes((.64, .022, .34, .012)), '')
    cb.ax.tick_params(labelsize=7)
    return fig, dict(case=CASE, tv=tv, profile=prof.tolist())


if __name__ == '__main__':
    ps.style()
    fig, data = build()
    print(ps.save(fig, ps.OUT, 'Figure_0'), round(data['tv'], 3))
