"""Figure 4 (Experiment 4): grammar construction.

Program forms are read from the completed program text (rules in FORMS below). Cell number:
programs; colour: mean TV of the cell (unusable programs score 1); hatched: no usable program.
"""
import re

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch, Rectangle

from figures import style as ps
from jev import core, grammar as gm

OUT = ps.ROOT / 'supplementary' / 'figures'

TV_CMAP = LinearSegmentedColormap.from_list('tv', ['#f4f2ee', '#c9d3de', '#7d93ab', '#3d5670', '#172c40'])
COLUMNS = ['Constant', 'Exponential', 'Gaussian shape', 'Laplace shape', 'Power']
COLUMN_LABEL = {'Constant': 'Constant\n(no x)', 'Exponential': r'$e^{\pm\lambda x}$', 'Gaussian shape': r'$e^{\pm x^2}$',
                'Laplace shape': r'$e^{-|x-\mu|}$', 'Power': r'$x^2$'}
X = re.compile(r'(?<![a-z_])x(?![a-z_])')


def form(program):
    """Form of a completed program, read from its text. Raises on a program no rule covers."""
    body = program.removeprefix('lambda x: ')
    if not X.search(body):
        return 'Constant'
    if 'sqrt(square(' in body and body.startswith('exp('):
        return 'Laplace shape'
    if body.startswith('exp(') and re.search(r'square\((negate\()?x\)', body):
        return 'Gaussian shape'
    if body.startswith('exp(') and 'square' not in body:
        return 'Exponential'
    if body == 'square(x)':
        return 'Power'
    raise ValueError(f'unclassified program: {program}')


def workflow(fig, rect, title_y):
    steps = [s['action'] for s in gm.EXAMPLE['construction_steps']]
    assert steps == gm.EXAMPLE_ACTIONS
    forms = [r'$e^{?}$', r'$e^{-?}$', r'$e^{-\sqrt{?}}$', r'$e^{-\sqrt{(?)^2}}$', r'$e^{-\sqrt{(?-?)^2}}$',
             r'$e^{-\sqrt{(x-?)^2}}$', r'$e^{-\sqrt{(x-p_0)^2}}$']
    labels = ['exp', 'negate', 'sqrt', 'square', 'subtract', 'x', 'new param.']
    fig.text(rect[0], title_y, 'A  Supplied Demonstration (Laplace Law)', fontsize=9.5, weight='bold')
    ax = fig.add_axes(rect)
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis('off')
    w, gap = .128, (1 - 7 * .128) / 6
    for i, (lab, f) in enumerate(zip(labels, forms)):
        x = i * (w + gap)
        ax.add_patch(FancyBboxPatch((x + .004, .06), w - .008, .88, boxstyle='round,pad=.004', fc='white', ec=ps.RULE,
                                    lw=.7, clip_on=False))
        ax.text(x + w / 2, .74, f'{i + 1} · {lab}', ha='center', va='center', fontsize=7.5, color=ps.MUTED)
        ax.text(x + w / 2, .33, f, ha='center', va='center', fontsize=10.5)
        if i < 6:
            ax.annotate('', (x + w + gap - .001, .4), (x + w - .002, .4),
                        arrowprops=dict(arrowstyle='-|>', color=ps.MUTED, lw=.8, mutation_scale=7))
    fig.text(rect[0], rect[1] - .03, r'Then the parameter question:  $p_0 = 1$ mm, the average of the readings.   '
             r'Code normalizes:  $f(x)=\frac{1}{2}e^{-|x-1|}$', fontsize=8.5, va='center')


def build():
    trs = core.read(core.DATA / 'exp4/trajectories.json')
    fams = ps.ROW_ORDER
    counts = np.zeros((10, len(COLUMNS)), int)
    usable = np.zeros_like(counts)
    tvs = {}
    for t in trs:
        i, j = fams.index(t['template'][0]), COLUMNS.index(form(t['program']))
        counts[i, j] += 1
        usable[i, j] += not t['failure']
        tvs.setdefault((i, j), []).append(t['tv'])
    assert counts.sum() == 100 and (counts.sum(axis=1) == 10).all()
    fig = plt.figure(figsize=(ps.WIDTH, 5.9))
    workflow(fig, (.02, .845, .96, .09), .955)
    fig.text(.02, .745, 'B  Constructed Law by Reference Family', fontsize=9.5, weight='bold')
    fig.text(.02, .72, 'Numbers count programs, 10 per reference family (5 settings × 2 menu orders).', fontsize=7.5,
             color=ps.MUTED)
    ax = fig.add_axes((.2, .12, .6, .5))
    mean = np.full(counts.shape, np.nan)
    for (i, j), v in tvs.items():
        mean[i, j] = np.mean(v)
    shown = np.where(usable > 0, mean, np.nan)
    mesh = ax.pcolormesh(np.arange(len(COLUMNS) + 1) - .5, np.arange(11) - .5, np.ma.masked_invalid(shown), cmap=TV_CMAP,
                         vmin=0, vmax=1, edgecolors=ps.BG, linewidth=1.6)
    for i in range(10):
        for j in range(len(COLUMNS)):
            n = counts[i, j]
            if not n:
                continue
            if not usable[i, j]:
                ax.add_patch(Rectangle((j - .46, i - .46), .92, .92, fc='#eceef0', ec='#b8bfc6', hatch='////', lw=0))
                ax.text(j, i, str(n), ha='center', va='center', fontsize=8, color=ps.INK, weight='bold')
                continue
            ax.text(j, i, str(n), ha='center', va='center', fontsize=8, weight='bold',
                    color='white' if shown[i, j] > .55 else ps.INK)
    ax.set_xticks(range(len(COLUMNS)), [COLUMN_LABEL[c] for c in COLUMNS], fontsize=8)
    ax.xaxis.tick_top()
    plt.setp(ax.get_xticklabels(), ha='center', va='bottom')
    ax.set_yticks(range(10), [ps.NAMES[f] for f in fams])
    ax.set_ylabel('Reference family', fontsize=8.5, labelpad=4)
    ax.tick_params(length=0, pad=2)
    ax.set_xlim(-.5, len(COLUMNS) - .5)
    ax.set_ylim(9.5, -.5)
    for s in ax.spines.values():
        s.set_visible(False)
    cax = fig.add_axes((.2, .06, .6, .018))
    cb = fig.colorbar(mesh, cax=cax, orientation='horizontal', ticks=[0, .25, .5, .75, 1])
    cb.ax.set_xticklabels(['0', '.25', '.5', '.75', '1'])
    cb.ax.tick_params(labelsize=7.5, length=2)
    cb.outline.set_visible(False)
    cb.set_label('Cell colour: mean TV of its programs (unusable scored 1; hatched: none usable)', fontsize=7.5)
    return fig, dict(counts=counts.tolist(), usable=usable.tolist())


if __name__ == '__main__':
    ps.style()
    fig, data = build()
    print(ps.save(fig, OUT, 'Figure_4'), data['usable'])
