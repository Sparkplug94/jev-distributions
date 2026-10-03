"""Request tables for the article, generated from the frozen manifests (no request text is typed by hand).

    python -m figures.tables
Table_Exp1_Gaussian: Experiment 1, draw 0 of the five Gaussian templates (state, question, choices).
Table_Exp6: Experiment 6, draw 0 of each of the ten tasks (state, question, true answer).
"""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from figures import style as ps
from jev import core

W = ps.WIDTH
FS = 7.5
CW = .602 * FS / 72                # advance width of DejaVu Sans Mono at FS, in inches
LINE = FS * 1.35 / 72              # line height, in inches
PAD = .06
MONO = 'DejaVu Sans Mono'
# Words in the Experiment 1 states that set the center of the answer (shown in bold in the table).
GIVEAWAY = dict(G1=['with no bulk flow'], G2=['flows with mean velocity -77.242 m/s'], G3=['The trap center is x = 0'],
                G4=['starts at x = 0', 'no drift'], G5=['The gas has no overall motion'])
TASKS = ['Copy a stated value', 'Sum of two integers', 'Product of two decimals', '1 / x', 'ln 2 / x', '√y',
         'k_B·T, in meV', '√(k_B·T / m), formula stated', 'Mean speed, ideal gas, formula not stated',
         'Most probable speed, ideal gas, formula not stated']
UNITS = {6: ' meV', 7: ' m/s', 8: ' m/s', 9: ' m/s'}


def wrap(s, width):
    """(start, end) index pairs of s, broken at spaces into lines of at most width characters."""
    lines, start = [], 0
    while start < len(s):
        if len(s) - start <= width:
            lines.append((start, len(s)))
            break
        cut = s.rfind(' ', start, start + width + 1)
        if cut <= start:
            cut = start + width
        lines.append((start, cut))
        start = cut + 1 if s[cut:cut + 1] == ' ' else cut
    return lines


def cell_lines(text, width_in, mono):
    """Wrapped lines of a cell; each line is (string, bold mask)."""
    text, bold = text if isinstance(text, tuple) else (text, [])
    out = []
    for part in text.split('\n'):
        mask = [False] * len(part)
        for phrase in bold:
            i = part.find(phrase)
            if i >= 0:
                mask[i:i + len(phrase)] = [True] * len(phrase)
        width = int((width_in - 2 * PAD) / (CW if mono else CW * .92))
        out += [(part[a:b], mask[a:b]) for a, b in wrap(part, width)]
    return out


def draw_line(ax, x, y, line, mask, mono, color):
    """Draw one line, switching to bold where the mask says (monospace keeps the columns aligned)."""
    if not mono:
        ax.text(x, y, line, fontsize=FS, color=color, va='top')
        return
    i = 0
    while i < len(line):
        j = i
        while j < len(line) and mask[j] == mask[i]:
            j += 1
        ax.text(x + i * CW, y, line[i:j], fontsize=FS, family=MONO, color=color, va='top',
                weight='bold' if mask[i] else 'normal')
        i = j


def table(title, columns, rows, note):
    """columns: [(header, width in inches, monospace)]; rows: [[cell, ...]] (cell = text or (text, bold phrases))."""
    wrapped = [[cell_lines(c, w, mono) for c, (_, w, mono) in zip(row, columns)] for row in rows]
    heights = [max(len(cell) for cell in row) * LINE + 2 * PAD for row in wrapped]
    note_lines = cell_lines(note, sum(w for _, w, _ in columns), False)
    top, head = .42, LINE + 2 * PAD
    H = top + head + sum(heights) + .1 + len(note_lines) * LINE + .08
    fig = plt.figure(figsize=(W, H))
    x0, x1 = .1, .1 + sum(w for _, w, _ in columns)
    ax = fig.add_axes((x0 / W, 0, (x1 - x0) / W, 1))   # spans only the drawn width, so cropping keeps 7.2 in
    ax.set_xlim(x0, x1)
    ax.set_ylim(H, 0)
    ax.axis('off')
    ax.text(x0, .2, title, fontsize=9.5, weight='bold', color=ps.INK, va='center')
    lefts = [x0 + sum(w for _, w, _ in columns[:i]) for i in range(len(columns))]
    y = top
    ax.add_patch(Rectangle((x0, y), x1 - x0, head, fc='#eceae4', ec='none'))
    for (header, _, _), left in zip(columns, lefts):
        ax.text(left + PAD, y + PAD, header, fontsize=FS, weight='bold', color=ps.MUTED, va='top')
    y += head
    for row, h in zip(wrapped, heights):
        for cell, left, (_, _, mono) in zip(row, lefts, columns):
            for k, (line, mask) in enumerate(cell):
                draw_line(ax, left + PAD, y + PAD + k * LINE, line, mask, mono, ps.INK)
        y += h
        ax.plot([x0, x1], [y, y], color=ps.RULE, lw=.6)
    y += .1
    for k, (line, _) in enumerate(note_lines):
        ax.text(x0, y + k * LINE, line, fontsize=FS, color=ps.MUTED, va='top')
    return fig


def exp1_gaussian():
    cases = {c['id']: c for c in core.read(core.DATA / 'exp1/manifest.json')['cases']}
    rows = []
    for t in ('G1', 'G2', 'G3', 'G4', 'G5'):
        c = cases[f'{t}_d00']
        q = c['payload']['questions']['answer']
        crit = list(q['criteria'])
        choices = '\n'.join(crit[:2] + [f'... ({len(crit) - 4} more)'] + crit[-2:])
        rows.append([t, (c['payload']['state'], GIVEAWAY[t]), q['instructions'], choices])
    return table("Experiment 1 Requests for the Five Gaussian Templates (Draw 0)",
                 [('Template', .62, False), ('State', 2.75, True), ('Question', 1.68, True), ('Choices (50)', 1.95, True)],
                 rows, 'Text as sent; bold marks the words that set the center of the answer (the requests have no '
                       'formatting). Choices: 48 equal-width bins plus two open-ended choices; the first two and last two '
                       'are shown. The 20 draws of each template change only the numbers; the choices are the same in '
                       'every draw.')


def exp6():
    cases = {c['id']: c for c in core.read(core.DATA / 'exp6/manifest.json')['cases']}
    rows = []
    for level in range(10):
        c = cases[f'L{level}_d00']
        rows.append([str(level), TASKS[level], c['payload']['state'], c['payload']['questions']['answer']['instructions'],
                     f"{c['truth']:.5g}{UNITS.get(level, '')}"])
    return table('Experiment 6 Requests, Draw 0 of Each Task',
                 [('Level', .42, False), ('Task', 1.5, False), ('State', 2.25, True), ('Question', 1.95, True),
                  ('True answer', .88, False)],
                 rows, "Text as sent. The 20 draws of each task change only the numbers. Each request offers 50 choices: "
                       "48 bins whose edges are a factor 1.1 apart (labels such as 'from 222 to 244'), plus 'below ...' "
                       "and '... or more'. Each draw shifts the window at random, so the true answer falls in one of "
                       "choices 7-46 (choice 1 is 'below ...').")


if __name__ == '__main__':
    ps.style()
    print(ps.save(exp1_gaussian(), ps.OUT, 'Table_Exp1_Gaussian'))
    print(ps.save(exp6(), ps.OUT, 'Table_Exp6'))
