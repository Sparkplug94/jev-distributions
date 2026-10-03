"""Shared data access and drawing helpers for the figures."""
import numpy as np

from figures import style as ps
from jev import cohort, core, physics as ph, shape

SETTINGS = {s['id']: s for s in cohort.load()}
EDGES = shape.EDGES * 100


def rows(experiment):
    return core.read(core.DATA / experiment / 'results.json')


def row_positions(families, group_gap=.45):
    y, pos, previous = 0., {}, None
    for f in families:
        if previous is not None:
            same = any(f in g and previous in g for g in ps.ROW_GROUPS)
            y += 1. if same else 1. + group_gap
        pos[f] = y
        previous = f
    return pos


def inward_end_ticks(ax):
    labels = ax.get_xticklabels()
    if labels:
        labels[0].set_ha('left')
        labels[-1].set_ha('right')


def fingerprint_row(ax, y, density, height=1.):
    z = np.log2(np.clip(np.asarray(density), 2.0 ** -ps.RATIO_LIMIT, 2.0 ** ps.RATIO_LIMIT))
    return ax.pcolormesh(EDGES, [y - height / 2, y + height / 2], z[None, :], cmap=ps.RATIO_CMAP,
                         vmin=-ps.RATIO_LIMIT, vmax=ps.RATIO_LIMIT, shading='flat', edgecolors=ps.BG, linewidth=.6)


def ratio_colorbar(fig, mesh, cax, label):
    cb = fig.colorbar(mesh, cax=cax, orientation='horizontal', ticks=ps.RATIO_TICKS)
    cb.ax.set_xticklabels(ps.RATIO_LABELS)
    cb.ax.tick_params(labelsize=8, length=2)
    cb.outline.set_visible(False)
    cb.set_label(label, fontsize=8)
    return cb


def mean_profile(ids, probabilities):
    """Mean percentile profile over settings; probabilities: dict id -> answer probabilities."""
    return np.mean([shape.profile(probabilities[i], SETTINGS[i]['expected']) for i in ids], axis=0)


def positions(setting):
    """x position of each answer choice in native units (tails half a bin outside the range)."""
    t = setting['template']
    if t[0] == 'B':
        (energy, _), _ = ph.law(t, setting['parameters'])
        return np.asarray(energy, float), None
    if t[0] in 'PI':
        return np.arange(len(setting['labels']), dtype=float), 'count'
    e = ph.edges(t)
    inner = e[np.isfinite(e)]
    w = inner[1] - inner[0]
    lo = np.where(np.isneginf(e[:-1]), e[1:] - w, e[:-1])
    hi = np.where(np.isposinf(e[1:]), e[:-1] + w, e[1:])
    return (lo + hi) / 2, 'bins'


def median_setting(tvs, family):
    """The setting of a family whose TV is the median of its 100 (rank 50 of 100)."""
    items = sorted((v, i) for i, v in tvs.items() if SETTINGS[i]['family'] == family)
    return items[len(items) // 2][1]


def ci_band(ax, stats, y, color):
    """The 95% CI as a shaded band."""
    ax.plot([stats['lower'], stats['upper']], [y, y], color=color, lw=3, alpha=.35, solid_capstyle='butt')


def forest_dot(ax, stats, y, color):
    """Mean as a dot on its shaded 95% CI."""
    ci_band(ax, stats, y, color)
    ax.plot(stats['mean'], y, 'o', ms=5.5, color=color, mec=ps.BG, mew=.8, zorder=5)


def forest_arrow(ax, start, stats, y, color):
    """Arrow from start (the direct mean) to stats['mean'], with the end's 95% CI shaded."""
    ci_band(ax, stats, y, color)
    ax.annotate('', (stats['mean'], y), (start, y),
                arrowprops=dict(arrowstyle='-|>', color=color, lw=1.3, mutation_scale=8, shrinkA=0, shrinkB=0))


XLABEL = dict(U='Position (µm)', G='Velocity (m/s)', I='Count k', L='Detuning (MHz)', X='Waiting time (s)',
              P='Count k', B='Level energy (meV)', M='Speed (m/s)', R='Distance (µm)', E='Energy (meV)',
              G3='Displacement (nm)', G4='Position (µm)', U4='Distance from wall (µm)', L3='Offset (MHz)')


def native_example(ax, sid, series, title=None, fontsize=7.5):
    """Theory and answer probabilities on the answer choices, in native units.

    series: [(label, probabilities, color)]; the first is drawn as theory. Triangles mark
    open-ended tail choices."""
    s = SETTINGS[sid]
    x, kind = positions(s)
    top = 0.
    for label, v, color in series:
        v = np.asarray(v, float)
        ax.plot(x, v, color=color, lw=1.1, marker='o', ms=1.6, label=label)
        top = max(top, v.max())
        if kind == 'bins':
            e = ph.edges(s['template'])
            if np.isneginf(e[0]):
                ax.plot(x[0], v[0], marker='<', ms=4, color=color, ls='none')
            if np.isposinf(e[-1]):
                ax.plot(x[-1], v[-1], marker='>', ms=4, color=color, ls='none')
    from matplotlib.ticker import MaxNLocator
    ax.set_ylim(0, top * 1.15)
    ax.yaxis.set_major_locator(MaxNLocator(3))
    ax.xaxis.set_major_locator(MaxNLocator(3))
    ax.tick_params(labelsize=fontsize, length=2, pad=1.5)
    ax.set_xlabel(XLABEL.get(s['template'], XLABEL[s['family']]), fontsize=fontsize, labelpad=1.5)
    if title:
        ax.set_title(title, fontsize=8.5, pad=3, loc='left')


def pp_curve(q, p, grid=np.linspace(0, 1, 101)):
    """Cumulative answer probability as a function of theoretical cumulative probability."""
    P = np.r_[0, np.cumsum(p)]
    Q = np.r_[0, np.cumsum(q)]
    # Choices with zero theoretical probability repeat a P value; keep Jev's cumulative value after the jump.
    P_rev, idx = np.unique(P[::-1], return_index=True)
    return np.interp(grid, P_rev / P_rev[-1], Q[::-1][idx] / Q[-1])
