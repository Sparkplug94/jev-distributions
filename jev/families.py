"""The ten families: menu labels, native parameters, candidate grids, and laws on the answer choices.

Candidate grids depend only on a template's fixed answer range (or, for Boltzmann, on the
listed energies), never on the true parameters. Any chosen family can be scored on any
template's choices; combinations that cannot be evaluated return None (scored TV = 1).
"""
import numpy as np
from scipy import stats
from scipy.special import softmax

from jev import physics as ph

ORDER = ['G', 'L', 'B', 'M', 'E', 'X', 'P', 'I', 'R', 'U']
LABEL = dict(G='Gaussian (normal)', L='Lorentzian (Cauchy)', B='Boltzmann (discrete energy levels)',
             M='Maxwell speed', E='Gamma', X='Exponential', P='Poisson', I='Binomial', R='Rayleigh',
             U='Uniform')

# Native parameters: (name, question text, kind). Question text is completed with the unit.
PARAMETERS = dict(
    G=[('mean', 'the mean', 'location'), ('sd', 'the standard deviation', 'scale')],
    L=[('center', 'the center', 'location'), ('hwhm', 'the half width at half maximum', 'scale')],
    B=[('kT', 'the thermal energy kT in the Boltzmann factor exp(-E/kT)', 'energy')],
    M=[('a', 'the scale parameter a, where the density is proportional to v^2 exp(-v^2/(2 a^2))', 'scale')],
    E=[('shape', 'the shape parameter k, where the density is proportional to x^(k-1) exp(-x/theta)', 'shape'),
       ('theta', 'the scale parameter theta, where the density is proportional to x^(k-1) exp(-x/theta)', 'scale')],
    X=[('rate', 'the rate', 'rate')],
    P=[('mean', 'the mean', 'count_mean')],
    I=[('N', 'the number of trials N', 'trials'), ('p', 'the success probability p', 'probability')],
    R=[('sigma', 'the scale parameter sigma, where the density is proportional to r exp(-r^2/(2 sigma^2))', 'scale')],
    U=[('lower', 'the lower endpoint', 'location'), ('upper', 'the upper endpoint', 'location')],
)


def answer_range(template, p):
    """(lo, hi) of the fixed answer choices; used for the candidate grids."""
    if template in ph.SIGNED:
        return -ph.SIGNED[template], ph.SIGNED[template]
    if template in ph.POSITIVE:
        return 0., 49 * ph.POSITIVE[template]
    if template in ph.INTERVAL:
        return ph.INTERVAL[template]
    if template[0] == 'P':
        return 0., float(ph.POISSON_TOP)
    if template[0] == 'I':
        return 0., float(ph.BINOMIAL_N)
    energy = ph.law(template, p)[0][0]
    return float(min(energy)), float(max(energy))


def unit_text(template, kind):
    u = ph.unit(template)
    if kind in ('shape', 'probability', 'trials'):
        return ''
    if kind == 'energy':
        return ', in meV'
    if kind == 'rate':
        return f', per {u[:-1] if u == "s" else u}' if u else ''
    if kind == 'count_mean':
        return ''
    return f', in {u}' if u else ''


def grid(template, p, kind):
    lo, hi = answer_range(template, p)
    span = hi - lo if hi > lo else 1.
    if kind == 'location':
        return np.linspace(lo, hi, 101)
    if kind == 'scale':
        return np.geomspace(span / 400, span, 100)
    if kind == 'rate':
        return np.geomspace(1 / span, 400 / span, 100)
    if kind == 'shape':
        return np.geomspace(.1, 30, 100)
    if kind == 'count_mean':
        return np.arange(1, 99) / 2
    if kind == 'trials':
        return np.arange(1, 101).astype(float)
    if kind == 'probability':
        return np.arange(1, 100) / 100
    if kind == 'energy':
        return np.geomspace(span / 1000, span * 100, 100)
    raise ValueError(kind)


def value_label(x):
    return f'{x:.4g}'


def frozen(family, theta):
    """A scipy law for a continuous or count family, or None."""
    t = theta
    with np.errstate(all='ignore'):
        if family == 'G':
            return stats.norm(t['mean'], t['sd'])
        if family == 'L':
            return stats.cauchy(t['center'], t['hwhm'])
        if family == 'M':
            return stats.maxwell(scale=t['a'])
        if family == 'E':
            return stats.gamma(a=t['shape'], scale=t['theta'])
        if family == 'X':
            return stats.expon(scale=1 / t['rate'])
        if family == 'R':
            return stats.rayleigh(scale=t['sigma'])
        if family == 'U':
            if t['upper'] <= t['lower']:
                return None
            return stats.uniform(t['lower'], t['upper'] - t['lower'])
        if family == 'P':
            return stats.poisson(t['mean'])
        if family == 'I':
            return stats.binom(int(t['N']), t['p'])
    return None


def on_choices(template, p, family, theta):
    """Probabilities of `family` with parameters `theta` on the template's answer choices, or None."""
    _, kind = ph.law(template, p)
    discrete = family in 'PI'
    if kind == 'levels':
        if family != 'B':
            return None
        (energy, _), _ = ph.law(template, p)
        g = np.array(p['degeneracies']) if template == 'B3' else np.ones(len(energy))
        return softmax(np.log(g) - (energy - energy.min()) / theta['kT'])
    if family == 'B':
        return None
    dist = frozen(family, theta)
    if dist is None:
        return None
    if kind in ('count', 'binomial'):
        top = ph.POISSON_TOP if kind == 'count' else ph.BINOMIAL_N
        k = np.arange(top + 1)
        if discrete:
            q = dist.pmf(k)
            if kind == 'count':
                q[-1] = dist.sf(top - 1)
            else:
                q[-1] += dist.sf(top)                  # mass above N_max would lie beyond the choices
        else:
            e = np.r_[-np.inf, k[1:] - .5, np.inf]
            q = ph.interval_mass(dist, e)
    else:
        e = ph.edges(template)
        if discrete:
            # Integer outcomes counted in the bin that contains them.
            support = np.arange(0, int(dist.ppf(1 - 1e-12)) + 2)
            idx = np.clip(np.searchsorted(e, support, side='right') - 1, 0, len(e) - 2)
            q = np.bincount(idx, weights=dist.pmf(support), minlength=len(e) - 1)
        else:
            q = ph.interval_mass(dist, e)
    q = np.asarray(q, float)
    if not np.isfinite(q).all() or q.sum() <= 0:
        return None
    return q / q.sum()


def reconstruct(template, p, family, specs, answer_weights, tie='median'):
    """Weighted mixture (product of marginals over all grid tuples) and MAP law on the choices.

    specs: list of (name, grid values); answer_weights: list of probability vectors.
    MAP ties resolve to the median tied grid index."""
    maps = {}
    for (name, values), w in zip(specs, answer_weights):
        tied = np.flatnonzero(w == w.max())
        maps[name] = float(values[tied[len(tied) // 2]]) if tie == 'median' else float(values[tied[0]])
    q_map = on_choices(template, p, family, maps)
    mix, total = None, 0.
    grids = np.meshgrid(*[np.arange(len(v)) for _, v in specs], indexing='ij')
    joint = np.ones(grids[0].shape)
    for g, w in zip(grids, answer_weights):
        joint = joint * w[g]
    for index in zip(*np.nonzero(joint > 1e-6 * joint.max())):
        theta = {name: float(values[i]) for (name, values), i in zip(specs, index)}
        q = on_choices(template, p, family, theta)
        weight = joint[index]
        if q is None:
            continue
        mix = weight * q if mix is None else mix + weight * q
        total += weight
    covered = total / joint.sum()
    return (None if mix is None else mix / total), q_map, maps, float(covered)


def truth(template, p):
    """True native parameters of the template's own family (for scoring and tests only)."""
    dist, kind = ph.law(template, p)
    f = template[0]
    if f == 'B':
        return dict(kT=ph.KB * p['T'] / ph.MEV)
    kw = dist.kwds
    if f == 'G':
        return dict(mean=kw.get('loc', 0.), sd=kw['scale'])
    if f == 'L':
        return dict(center=kw.get('loc', 0.), hwhm=kw['scale'])
    if f in 'MR':
        return {'a' if f == 'M' else 'sigma': kw['scale']}
    if f == 'E':
        return dict(shape=kw['a'], theta=kw['scale'])
    if f == 'X':
        return dict(rate=1 / kw['scale'])
    if f == 'P':
        return dict(mean=dist.args[0])
    if f == 'I':
        return dict(N=float(dist.args[0]), p=dist.args[1])
    if f == 'U':
        return dict(lower=kw['loc'], upper=kw['loc'] + kw['scale'])
    raise ValueError(template)


def specs(template, p, family):
    """[(name, grid, question text, unit text)] for a family's native parameters on this template."""
    return [(name, grid(template, p, kind), text, unit_text(template, kind)) for name, text, kind in PARAMETERS[family]]
