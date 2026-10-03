"""Shared figure style.

Offline presentation only: reads saved results and never calls a model. Figures target a
Substack column (about 728 px wide on desktop), so they are authored 7.2 in wide with fonts
of 7.5 pt or more.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.text
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / 'figures'

BG = '#faf9f6'
INK = '#172c40'        # theory and text
MUTED = '#536576'
RULE = '#c5cbd1'
GRID = '#e2e5e7'
COLORS = dict(theory=INK, direct='#de7938', mixture='#279580', map='#9167a4',
              blue='#2465b0', gray='#8a949e')

ROW_ORDER = ['U', 'G', 'I', 'L', 'X', 'P', 'B', 'M', 'R', 'E']
ROW_GROUPS = [['U', 'G', 'I', 'L'], ['X', 'P', 'B'], ['M', 'R', 'E']]
NAMES = dict(U='Uniform', G='Gaussian', I='Binomial', L='Lorentzian', X='Exponential',
             P='Poisson', B='Boltzmann', M='Maxwell Speed', R='Rayleigh', E='Gamma Energy')

WIDTH = 7.2            # inches; one Substack column
DPI = 250
COLUMN_PX = 728        # Substack desktop column
PHONE_PX = 390

# Diverging map for log2(Jev / theory): blue = deficit, orange = excess,
# neutral midpoint = theory. Poles reuse the house blue and orange.
RATIO_CMAP = LinearSegmentedColormap.from_list(
    'ratio', ['#123f7a', '#2465b0', '#9fbde3', '#f4f2ee', '#f2b98f', '#de7938', '#8f3f0e'])
RATIO_LIMIT = 3        # log2 units: 1/8 to 8 times theory
RATIO_TICKS = [-3, -2, -1, 0, 1, 2, 3]
RATIO_LABELS = ['1/8', '1/4', '1/2', '1', '2', '4', '8']


def style():
    plt.rcParams.update({
        'font.family': 'DejaVu Sans', 'font.size': 8.5,
        'axes.titlesize': 9.5, 'axes.titleweight': 'bold', 'axes.labelsize': 8.5,
        'xtick.labelsize': 8, 'ytick.labelsize': 8, 'legend.fontsize': 8,
        'figure.facecolor': BG, 'axes.facecolor': BG, 'savefig.facecolor': BG,
        'axes.spines.top': False, 'axes.spines.right': False,
        'axes.edgecolor': RULE, 'axes.labelcolor': INK, 'text.color': INK,
        'xtick.color': MUTED, 'ytick.color': MUTED, 'grid.color': GRID,
        'axes.titlelocation': 'left', 'pdf.fonttype': 42, 'svg.fonttype': 'none'})


def legibility(fig):
    """Smallest visible text size and its height in CSS px at column and phone widths."""
    fig.canvas.draw()
    sizes = [t.get_fontsize() for t in fig.findobj(matplotlib.text.Text)
             if t.get_visible() and t.get_text().strip()]
    width = fig.get_size_inches()[0]
    smallest = min(sizes)
    return dict(width_in=round(float(width), 2), smallest_pt=float(smallest),
                smallest_px_at_728=round(smallest * COLUMN_PX / (72 * width), 1),
                smallest_px_at_390=round(smallest * PHONE_PX / (72 * width), 1))


def save(fig, folder, name, formats=('png', 'pdf', 'svg')):
    folder.mkdir(parents=True, exist_ok=True)
    check = legibility(fig)
    for ext in formats:
        fig.savefig(folder / f'{name}.{ext}', dpi=DPI, bbox_inches='tight', pad_inches=0.08)
    # Width after tight cropping sets the real on-screen scale.
    from matplotlib.image import imread
    px = imread(folder / f'{name}.png').shape[1]
    width = px / DPI
    check.update(width_in=round(width, 2),
                 smallest_px_at_728=round(check['smallest_pt'] * COLUMN_PX / (72 * width), 1),
                 smallest_px_at_390=round(check['smallest_pt'] * PHONE_PX / (72 * width), 1))
    plt.close(fig)
    return check


def panel_label(ax, letter, text, x=-0.02, y=1.02, **kw):
    ax.text(x, y, f'{letter}  {text}', transform=ax.transAxes, ha='left', va='bottom',
            fontsize=9.5, weight='bold', color=INK, **kw)
