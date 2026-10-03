"""Table of the Experiment 7 requests and its controls: state, question, tested factor and answer menu, by row.

    python -m figures.table_exp7
Menu ranges and bin widths are read from experiments/exp7.py and experiments/exp7c.py; the state templates
match the frozen manifests (checked in __main__ against draw 0 of every row)."""
import textwrap

import matplotlib.pyplot as plt

from experiments import exp7, exp7c
from figures import style as ps
from jev import core

MONO = 'DejaVu Sans Mono'
K = 'k_B = 1.380649 × 10^-23 J/K'
AMU = '1 atomic mass unit = 1.66054 × 10^-27 kg'


def menu(edges):
    def num(x):
        return f'{x:,.0f}' if x >= 100 else f'{x:.3g}'
    return f'{num(edges[0])}–{num(edges[-1])}; bins ×{edges[1] / edges[0]:.2f}'


def rows():
    a, b = exp7.menu_edges('A'), exp7.menu_edges('B')
    both = f'A: {menu(a)}; B: {num_range(b)}, A shifted up 0.5 decade'
    return [
        ('RC1', 'a = ⟨a⟩; b = ⟨b⟩; c = ⟨c⟩.', 'Evaluate a × b.', '1 operation (control, on R1\'s values)',
         menu(exp7c.menu_edges('RC1'))),
        ('RC2', 'a = ⟨a⟩; b = ⟨b⟩; c = ⟨c⟩.', 'Evaluate a × b / c.', '2 operations (control, on R1\'s values)',
         menu(exp7c.menu_edges('RC2'))),
        ('R1', 'a = ⟨a⟩; b = ⟨b⟩; c = ⟨c⟩.', 'Evaluate sqrt(a × b / c).', '3-operation chain', menu(exp7.menu_edges('R1'))),
        ('R2', 'a = ⟨a⟩ × 10^⟨p⟩; b = ⟨b⟩; c = ⟨c⟩ × 10^⟨q⟩.', 'Evaluate sqrt(a × b / c).', 'powers of ten',
         f'A: {menu(a)}'),
        ('R3', f'{K}; T = ⟨T⟩ K; m = ⟨m⟩ × 10^⟨e⟩ kg.', 'Evaluate sqrt(k_B × T / m), in m/s.',
         'physical names and units, all values given', both),
        ('R4', f'{K}; T = ⟨T⟩ K; m = ⟨m⟩ atomic mass units; {AMU}.', 'same as R3', 'unit conversion, factor given',
         'A and B'),
        ('R5', f'{K}; T = ⟨T⟩ K; m = ⟨m⟩ atomic mass units.', 'same as R3', 'recall of the atomic mass unit', 'A and B'),
        ('R6', 'T = ⟨T⟩ K; m = ⟨m⟩ atomic mass units.', 'same as R3', 'recall of k_B and the atomic mass unit', 'A and B'),
        ('R7', f'{K}; T = ⟨T⟩ K; m = ⟨m⟩ atomic mass units; {AMU}; f = ⟨f⟩.', 'Evaluate sqrt(f × k_B × T / m), in m/s.',
         'use of the stated formula', 'A and B'),
    ]


def num_range(edges):
    def num(x):
        return f'{x:,.0f}' if x >= 100 else f'{x:.3g}'
    return f'{num(edges[0])}–{num(edges[-1])}'


NOTES = ('Every menu: 40 choices (38 log-spaced bins, "below …" and "… or more"), fixed per row: it does not '
         'depend on the draw. 20 draws per row. RC1, RC2, R1: a and c log-uniform in 1–10, b in 100–1000. R2: a and c '
         'mantissas in 1–10, p from −24 to −22, q from −27 to −25. R3–R7: T in 100–1000 K and m in 1–200 atomic mass '
         'units (not whole numbers; never within 2% of 2, 4, 28, 32, 40 or 44; T never within 1% of 273, 293, 298 or 300 K), chosen so that √(k_B T / m) spreads '
         'over 80–2400 m/s; the same T and m in R3–R7 for a given draw. R7: f log-uniform in 0.01–100.')
COLS = [('Row', .38, 6, None), ('State', 2.4, 34, MONO), ('Question', 1.55, 22, MONO), ('Tests', 1.25, 22, None),
        ('Answer menu', 1.42, 25, None)]
LINE = .145                 # inches per text line


def build():
    table = rows()
    wrapped = [[textwrap.wrap(cell, w) or [''] for cell, (_, _, w, _) in zip(row, COLS)] for row in table]
    heights = [max(len(c) for c in r) * LINE + .1 for r in wrapped]
    notes = textwrap.wrap(NOTES, 120)
    W = ps.WIDTH
    H = .55 + .3 + sum(heights) + .15 + len(notes) * .14 + .1
    fig = plt.figure(figsize=(W, H))
    x0, x1, y0, y1 = .08, W - .08, .02, H - .02
    ax = fig.add_axes((x0 / W, 1 - y1 / H, (x1 - x0) / W, (y1 - y0) / H))
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)
    ax.axis('off')
    ax.text(.1, .22, 'Experiment 7 Requests: State, Question, Tested Factor and Answer Menu, by Row', fontsize=10,
            weight='bold', va='center')
    xs = [.1]
    for _, w, _, _ in COLS[:-1]:
        xs.append(xs[-1] + w)
    y = .55
    for x, (head, _, _, _) in zip(xs, COLS):
        ax.text(x, y, head, fontsize=8, weight='bold', va='center', color=ps.INK)
    y += .17
    ax.plot([.1, W - .1], [y, y], color=ps.INK, lw=.8)
    for r, h in zip(wrapped, heights):
        for x, cell, (_, _, _, font) in zip(xs, r, COLS):
            for j, line in enumerate(cell):
                ax.text(x, y + .1 + LINE * j, line, fontsize=7.5, va='top', family=font or 'DejaVu Sans',
                        color=ps.INK, weight='bold' if x == xs[0] else None)
        y += h
        ax.plot([.1, W - .1], [y, y], color=ps.RULE, lw=.6)
    y += .15
    for j, line in enumerate(notes):
        ax.text(.1, y + .14 * j, line, fontsize=7.5, va='top', color=ps.MUTED)
    return fig


def check():
    """The templates above match draw 0 of every row in the frozen manifests."""
    import re
    got = {c['row']: c['payload'] for name in ('exp7', 'exp7c')
           for c in core.read(core.DATA / name / 'manifest.json')['cases'] if c['draw'] == 0 and c['menu'] in ('R1', 'A', 'RC1', 'RC2')}
    for row, state, question, *_ in rows():
        pattern = re.escape(state).replace('⟨a⟩', '[0-9.]+').replace('⟨b⟩', '[0-9.]+')
        for key in ('c', 'p', 'q', 'T', 'm', 'e', 'f'):
            pattern = pattern.replace(f'⟨{key}⟩', '-?[0-9.]+')
        assert re.fullmatch(pattern, got[row]['state']), (row, got[row]['state'])
        q = got[row]['questions']['answer']['instructions']
        assert question in (q, 'same as R3') and (question != 'same as R3' or q == got['R3']['questions']['answer']['instructions']), (row, q)
    print('table templates match the frozen requests')


if __name__ == '__main__':
    check()
    ps.style()
    print(ps.save(build(), ps.OUT, 'Table_Exp7'))
