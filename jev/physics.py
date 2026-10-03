"""Scenario templates, parameter draws, exact laws and the fixed answer choices.

Requests send the scenario and the question only (see experiments/requests.py).

Every template has a scenario (the physical setup) and a question (the measurement).
Parameters are drawn so that the scale of the law varies by about a factor of 2
within a template. The answer choices of a template are fixed: they do not depend
on the drawn parameters, so they do not reveal the scale of the true law.
Adapted from an earlier version of this project (not included). The question is separated from the scenario, and
three sentences that stated part of the answer were removed (G4 and the Rayleigh assumption gave the
mean-square displacement 2*D*t; L5 said how the frequency is distributed). No text tells Jev to give a
probability distribution.
"""
import math

import numpy as np
from scipy import stats
from scipy.special import softmax

KB = 1.380649e-23
AMU = 1.66053906660e-27
MEV = 1.602176634e-22

FAMILIES = dict(G='Gaussian', L='Lorentzian', B='Boltzmann', M='Maxwell speed', E='Gamma energy',
                X='Exponential', P='Poisson', I='Binomial', R='Rayleigh', U='Uniform')

# (scenario, question); braces are filled with the drawn parameters.
TEMPLATES = {
    'G1': ('A dilute classical ideal gas is in thermal equilibrium at T = {T} K, with no bulk flow. Each particle has mass {m} atomic mass units. I select one particle uniformly from the gas.',
           'What is its signed x component of velocity, in m/s?'),
    'G2': ('A dilute classical gas has local temperature {T} K and flows with mean velocity {u} m/s along the x axis. Its particles have mass {m} atomic mass units.',
           'What signed x velocity does a randomly selected particle have in the laboratory frame, in m/s?'),
    'G3': ('A classical bead is in thermal equilibrium at {T} K in a one-dimensional harmonic trap with potential U(x) = kappa*x^2/2 and kappa = {kappa} pN/nm. The trap center is x = 0, and other forces are negligible.',
           "What is the bead's signed displacement x, in nm, in a randomly timed equilibrium observation?"),
    'G4': ('A tracer starts at x = 0 and undergoes ideal diffusion on an unbounded line, with diffusion coefficient {D} square micrometers/s and no drift.',
           'At time {t} s, what is its signed position x, in micrometers?'),
    'G5': ('I am one atom of mass {m} atomic mass units in a large, dilute classical gas equilibrated with a reservoir at {Tc} degrees Celsius. The gas has no overall motion. Ignore gravity.',
           'If you observe me at a random instant, what is my signed velocity along the vertical axis, in m/s?'),
    'L1': ('An isolated transition emits around frequency {nu0} THz with half width at half maximum {gamma} MHz, due solely to exponential decay of the excited state. A photon is randomly selected from this line.',
           'What is its frequency detuning from the line center, in MHz?'),
    'L2': ("An atom's excited-state population decays exponentially with lifetime {tau} ns. Its transition frequency is {nu0} THz, and there is no pure dephasing.",
           'For one emitted photon, what is the frequency detuning from the transition frequency, in MHz?'),
    'L3': ('An isolated emission line has center {delta} MHz above a reference laser and half width at half maximum {gamma} MHz. Its broadening comes solely from an exponentially decaying excited state.',
           'For a randomly selected emitted photon, what is its frequency relative to the reference laser, in MHz?'),
    'L4': ('Photons are emitted by an isolated transition with exponential excited-state decay. The spectral line has full width at half maximum {fwhm} MHz.',
           'What is the signed detuning, in MHz, of one randomly selected photon from the line center?'),
    'L5': ('A photon has temporal field amplitude proportional to exp(-t/{tauA}) for t >= 0, where {tauA} is in ns, multiplying an optical carrier at {nu0} THz.',
           'What is its frequency detuning from the carrier, in MHz?'),
    'B1': ('An atom has {M} nondegenerate internal levels with energies E_j = j*{Delta} meV, j = 0 through {Mminus1}. It is at temperature {T} K.',
           'Which level j will a measurement of one randomly selected atom find?'),
    'B2': ('A molecule has nondegenerate internal energies {energies} meV and is at temperature {T} K.',
           'Which of these energy levels does a randomly selected molecule occupy?'),
    'B3': ('A system at temperature {T} K has internal energies {energies} meV. The respective numbers of distinct states at these energies are {degeneracies}.',
           'Which energy level will a measurement find, without distinguishing states within a level?'),
    'B4': ('An impurity has exactly three nondegenerate internal configurations A, B, C with energies 0, {Delta}, and {twoDelta} meV. It is equilibrated at {T} K.',
           'Which configuration is found in a randomly timed measurement?'),
    'B5': ('A molecule at temperature {T} K has nondegenerate internal levels with energies {shiftedEnergies} meV relative to the stated reference.',
           'Which level does it occupy in an equilibrium measurement?'),
    'M1': ('A gas at {T} K contains particles of mass {m} atomic mass units and has no bulk flow.',
           'What is the speed, in m/s, of a randomly selected particle?'),
    'M2': ('I am an atom of mass {m} atomic mass units bouncing around a container at {Tc} degrees Celsius. There is no overall gas flow.',
           'At a random instant, how fast am I moving, in m/s, counting motion in all three directions?'),
    'M3': ('A randomly chosen atom has velocity components vx, vy, vz in a stationary gas at {T} K. Its mass is {m} atomic mass units.',
           'What value of sqrt(vx^2 + vy^2 + vz^2), in m/s, will an instantaneous observation find?'),
    'M4': ("A gas flows at {u} m/s along x, with local temperature {T} K and particle mass {m} atomic mass units. An observer moving with the mean gas flow measures the magnitude of one randomly selected particle's velocity.",
           'What speed do they observe, in m/s?'),
    'M5': ('A stationary gas mixture is equilibrated at {T} K. A dilute trace species has mass {m} atomic mass units. Select an atom uniformly from that species in the volume.',
           'What is its instantaneous speed, in m/s?'),
    'E1': ('I am a particle in a three-dimensional dilute ideal gas in a container at {Tc} degrees Celsius.',
           'At a random instant, what is my translational kinetic energy, in meV?'),
    'E2': ('A classical particle moves freely in two dimensions, with temperature {T} K. Motion in the third direction is absent.',
           'What is its instantaneous total translational kinetic energy, in meV?'),
    'E3': ('A classical particle moves freely along one dimension at temperature {T} K. It has no motion in the other two directions.',
           'What is its instantaneous kinetic energy, in meV?'),
    'E4': ('Select two independent particles from a three-dimensional dilute ideal gas at {T} K.',
           'What is the sum of their instantaneous translational kinetic energies, in meV?'),
    'E5': ('Select {nParticles} independent particles from a three-dimensional dilute ideal gas at {T} K.',
           'What total translational kinetic energy, in meV, is measured for these particles together?'),
    'X1': ('An unstable nucleus has a constant decay rate and half-life {h} s. Start with one undecayed nucleus.',
           'How long until it decays, in seconds?'),
    'X2': ('A nucleus with constant decay rate and half-life {h} s has already survived {age} s.',
           'Conditional on this survival, how much additional time, in seconds, remains until it decays?'),
    'X3': ('Ideal independent detector events occur at a constant rate {r} per second, without dead time or bunching.',
           'From an arbitrary starting instant, how long until the next event, in seconds?'),
    'X4': ('There are {N} independent undecayed nuclei, each with a constant decay rate and half-life {h} s.',
           'How long until the first nucleus in the group decays, in seconds?'),
    'X5': ('An excited system can decay through either of two independent channels with constant hazard rates {r1} and {r2} per second.',
           'How long until it first decays through either channel, in seconds?'),
    'P1': ('A detector registers events at mean rate {r} per second.',
           'How many events are registered during an interval of {w} s?'),
    'P2': ('Photons arrive at mean rate {r} per second. Each is independently detected with probability {p}.',
           'How many detections occur in an interval of {w} s?'),
    'P3': ('Independent signal and background sources produce detector events at rates {r1} and {r2} per second.',
           'How many total events are recorded in {w} s?'),
    'P4': ('Independent, noninteracting particles are distributed homogeneously in a very large reservoir at mean density {rho} particles per cubic micrometer. The total particle count in a small observation region is unconstrained.',
           'How many particles are inside a region of volume {volume} cubic micrometers?'),
    'P5': ('Independent photons arrive at a beamsplitter at mean rate {r} per second. Each reaches the monitored output port with probability {p}. An ideal detector counts that port for {w} s.',
           'How many photons does it record?'),
    'I1': ('Exactly {N} independent photons encounter a beamsplitter. Each photon is transmitted with probability {p}.',
           'How many photons are transmitted?'),
    'I2': ('Start with exactly {N} independent undecayed nuclei with constant decay rates and half-life {h} s. Each nucleus can decay only once.',
           'During the next {window} s, how many of these nuclei decay?'),
    'I3': ('Prepare {N} independent spin-1/2 particles identically. A measurement along the chosen axis gives spin up with probability {p} for each particle.',
           'How many spin-up outcomes occur when every particle is measured once?'),
    'I4': ('Exactly {N} photons independently strike a detector. Each photon is registered with probability {p}, with no dark counts or dead time.',
           'How many are registered?'),
    'I5': ('A box contains exactly {N} independent classical ideal-gas particles, uniformly distributed at equilibrium. A designated subvolume occupies fraction {p} of the box.',
           'In one snapshot, how many particles are in that subvolume?'),
    'R1': ('A tracer starts at the origin and diffuses with coefficient {D} square micrometers/s.',
           'After {t} s, what is its straight-line distance from its starting point, in micrometers?'),
    'R2': ('A fluorescent tracer diffuses freely across an effectively infinite flat membrane with coefficient {D} square micrometers/s. Two images are taken {t} s apart.',
           'What is the distance between its positions in those images, in micrometers?'),
    'R3': ('A particle starts at coordinates ({x0}, {y0}) micrometers and diffuses with coefficient {D} square micrometers/s.',
           'After {t} s, what is its distance from that starting point, in micrometers?'),
    'R4': ('Two noninteracting tracers start at the same point and diffuse independently with coefficients {D1} and {D2} square micrometers/s.',
           'After {t} s, what is the distance between them, in micrometers?'),
    'R5': ('I am a tiny tracer wandering on a flat, unbounded surface. My diffusion coefficient is {D} square micrometers/s. You mark where I am now and look again {t} s later.',
           'How far am I from that mark in a straight line, in micrometers?'),
    'U1': ('A particle is confined to the interval 0 <= x <= {L} micrometers.',
           'What is its position x in an equilibrium observation, in micrometers?'),
    'U2': ('A particle is confined between x = {a} and x = {right} micrometers.',
           'What x coordinate, in micrometers, is observed in an equilibrium measurement?'),
    'U3': ('An ideal gas occupies a rectangular box whose x dimension runs from 0 to {L} micrometers.',
           'What is the x coordinate of a randomly selected atom, in micrometers?'),
    'U4': ('A particle moves in a one-dimensional box of length {L} micrometers.',
           'What is its distance from the right wall, in micrometers, in an equilibrium observation?'),
    'U5': ('I am a classical particle moving freely in a box between x = {a} and x = {right} micrometers. The walls reflect me, and the interior has no preferred location.',
           'At a random equilibrium instant, where am I along x, in micrometers?'),
}


# Fixed masses (atomic mass units) per template, so the thermal scale varies only with T.
MASS = dict(G1=40, G2=4, G5=20, M1=40, M2=20, M3=84, M4=4, M5=20)
SHAPE = dict(E1=1.5, E2=1.0, E3=0.5, E4=3.0, E5=6.0)
BINOMIAL_N = 49


def rounded(x, digits=5):
    return float(f'{x:.{digits}g}')


def sample(template, rng):
    """Draw the parameters of one setting. Scales vary by about a factor of 2 per template."""
    log = lambda lo, hi: rounded(math.exp(rng.uniform(math.log(lo), math.log(hi))))
    uni = lambda lo, hi: rounded(rng.uniform(lo, hi))
    f, p = template[0], {}
    if f == 'G':
        if template in ('G1', 'G2', 'G5'):
            p.update(m=MASS[template], T=log(200, 800))
            if template == 'G2':
                p['u'] = uni(-500, 500)
            if template == 'G5':
                p['Tc'] = rounded(p.pop('T') - 273.15)
        elif template == 'G3':
            p.update(T=log(280, 320), kappa=log(.01, .035))
        else:
            p.update(D=log(.5, 1), t=log(1, 2))
    elif f == 'L':
        if template in ('L1', 'L2', 'L5'):
            p['nu0'] = uni(400, 800)
        if template in ('L1', 'L3'):
            p['gamma'] = log(5, 10)
        if template == 'L2':
            p['tau'] = log(8, 16)
        if template == 'L3':
            p['delta'] = uni(-15, 15)
        if template == 'L4':
            p['fwhm'] = log(10, 20)
        if template == 'L5':
            p['tauA'] = log(16, 32)
    elif f == 'B':
        T = log(100, 1000)
        M = int(rng.integers(3, 9))
        Delta = rounded(math.exp(rng.uniform(math.log(.1), math.log(5))) * KB * T / MEV)
        levels = np.r_[0., np.cumsum(rng.uniform(.2, 2., M - 1) * Delta)]
        offset = rng.uniform(-5 * Delta, 5 * Delta)
        p.update(T=T, M=M, Mminus1=M - 1, Delta=Delta, twoDelta=rounded(2 * Delta),
                 energies=[rounded(x) for x in levels],
                 shiftedEnergies=[rounded(x + offset) for x in levels],
                 degeneracies=[int(x) for x in rng.integers(1, 5, M)])
    elif f == 'M':
        p.update(m=MASS[template], T=log(200, 800))
        if template == 'M4':
            p['u'] = uni(-500, 500)
        if template == 'M2':
            p['Tc'] = rounded(p.pop('T') - 273.15)
    elif f == 'E':
        T = log(300, 600)
        if template == 'E1':
            p['Tc'] = rounded(T - 273.15)
        else:
            p['T'] = T
        if template == 'E5':
            p['nParticles'] = 4
    elif f == 'X':
        if template in ('X1', 'X2'):
            p['h'] = log(10, 20)
        if template == 'X2':
            p['age'] = uni(0, 50)
        if template == 'X3':
            p['r'] = log(.05, .1)
        if template == 'X4':
            p.update(N=5, h=log(50, 100))
        if template == 'X5':
            p.update(r1=log(.025, .05), r2=log(.025, .05))
    elif f == 'P':
        lam = math.exp(rng.uniform(math.log(12), math.log(24)))
        if template == 'P1':
            p['r'] = log(2, 5)
            p['w'] = rounded(lam / p['r'])
        elif template in ('P2', 'P5'):
            p.update(r=log(4, 10), p=uni(.3, .9))
            p['w'] = rounded(lam / (p['r'] * p['p']))
        elif template == 'P3':
            p.update(r1=log(1, 3), r2=log(1, 3))
            p['w'] = rounded(lam / (p['r1'] + p['r2']))
        else:
            p['rho'] = log(.5, 2)
            p['volume'] = rounded(lam / p['rho'])
    elif f == 'I':
        p['N'] = BINOMIAL_N
        if template == 'I2':
            p['h'] = log(10, 100)
            q = rng.uniform(.1, .9)
            p['window'] = rounded(-p['h'] * math.log2(1 - q))
        else:
            p['p'] = uni(.1, .9)
    elif f == 'R':
        p['t'] = log(1, 2)
        if template == 'R4':
            p.update(D1=log(.25, .5), D2=log(.25, .5))
        else:
            p['D'] = log(.5, 1)
        if template == 'R3':
            p.update(x0=uni(-10, 10), y0=uni(-10, 10))
    elif f == 'U':
        p['L'] = uni(5, 10)
        if template in ('U2', 'U5'):
            p['a'] = uni(-5, 5)
            p['right'] = rounded(p['a'] + p['L'])
            del p['L']
    return p


def temperature(template, p):
    return p['Tc'] + 273.15 if 'Tc' in p else p['T']


def law(template, p):
    """The exact law, computed from the stated (rounded) parameters: (frozen scipy law or level probabilities, kind)."""
    f = template[0]
    a = None
    if f in 'GM' and 'm' in p:
        a = math.sqrt(KB * temperature(template, p) / (p['m'] * AMU))
    if f == 'G':
        if template == 'G3':
            s = math.sqrt(KB * p['T'] / (p['kappa'] * 1e-3)) * 1e9
        elif template == 'G4':
            s = math.sqrt(2 * p['D'] * p['t'])
        else:
            s = a
        return stats.norm(loc=p.get('u', 0.), scale=s), 'signed'
    if f == 'L':
        g = {'L2': lambda: 1000 / (4 * math.pi * p['tau']), 'L4': lambda: p['fwhm'] / 2,
             'L5': lambda: 1000 / (2 * math.pi * p['tauA'])}.get(template, lambda: p['gamma'])()
        return stats.cauchy(loc=p.get('delta', 0.), scale=g), 'signed'
    if f == 'B':
        T = p['T']
        if template == 'B1':
            energy = np.arange(p['M']) * p['Delta']
        elif template == 'B4':
            energy = np.array([0., p['Delta'], p['twoDelta']])
        else:
            energy = np.array(p['shiftedEnergies'] if template == 'B5' else p['energies'])
        g = np.array(p['degeneracies']) if template == 'B3' else np.ones(len(energy))
        return (energy, softmax(np.log(g) - (energy - energy.min()) / (KB * T / MEV))), 'levels'
    if f == 'M':
        return stats.maxwell(scale=a), 'positive'
    if f == 'E':
        shape = 1.5 * p['nParticles'] if template == 'E5' else SHAPE[template]
        return stats.gamma(a=shape, scale=KB * temperature(template, p) / MEV), 'positive'
    if f == 'X':
        rate = {'X1': lambda: math.log(2) / p['h'], 'X2': lambda: math.log(2) / p['h'], 'X3': lambda: p['r'],
                'X4': lambda: p['N'] * math.log(2) / p['h'], 'X5': lambda: p['r1'] + p['r2']}[template]()
        return stats.expon(scale=1 / rate), 'positive'
    if f == 'P':
        mu = {'P1': lambda: p['r'] * p['w'], 'P2': lambda: p['r'] * p['p'] * p['w'],
              'P3': lambda: (p['r1'] + p['r2']) * p['w'], 'P4': lambda: p['rho'] * p['volume'],
              'P5': lambda: p['r'] * p['p'] * p['w']}[template]()
        return stats.poisson(mu), 'count'
    if f == 'I':
        prob = -math.expm1(-math.log(2) * p['window'] / p['h']) if template == 'I2' else p['p']
        return stats.binom(p['N'], prob), 'binomial'
    if f == 'R':
        D = p['D1'] + p['D2'] if template == 'R4' else p['D']
        return stats.rayleigh(scale=math.sqrt(2 * D * p['t'])), 'positive'
    if f == 'U':
        lo, hi = (p['a'], p['right']) if template in ('U2', 'U5') else (0., p['L'])
        return stats.uniform(loc=lo, scale=hi - lo), 'interval'
    raise ValueError(template)


def fmt(x):
    return f'{x:.8g}'


def question(template, p):
    return TEMPLATES[template][1].format(**p)


# ---------------- fixed answer choices (identical for every draw of a template) ----------------
# Signed laws: 'below -R', 48 bins of width R/24, 'R or more' (50 choices).
SIGNED = dict(G1=1200, G2=4800, G3=60, G4=6, G5=1920, L1=72, L2=72, L3=96, L4=72, L5=72)
# Nonnegative laws: 49 bins of width w from 0, then '49w or more' (50 choices).
POSITIVE = dict(M1=30, M2=50, M3=25, M4=100, M5=50, E1=8, E2=6, E3=5, E4=10, E5=15,
                X1=3, X2=3, X3=2, X4=3, X5=2, R1=.15, R2=.15, R3=.15, R4=.15, R5=.15)
# Bounded positions: 50 bins covering every drawn box.
INTERVAL = dict(U1=(0, 10), U2=(-5, 15), U3=(0, 10), U4=(0, 10), U5=(-5, 15))
POISSON_TOP = 49          # choices 0..48 and '49 or more'
UNITS = dict(G='m/s', L='MHz', M='m/s', E='meV', X='s', R='micrometers', U='micrometers')


def unit(template):
    return dict(G3='nm', G4='micrometers').get(template, UNITS.get(template[0], ''))


def edges(template):
    """Bin edges of the fixed choices (continuous templates); +-inf mark open tail bins."""
    if template in SIGNED:
        R = SIGNED[template]
        return np.r_[-np.inf, np.linspace(-R, R, 49), np.inf]
    if template in POSITIVE:
        w = POSITIVE[template]
        return np.r_[np.arange(50) * w, np.inf]
    if template in INTERVAL:
        lo, hi = INTERVAL[template]
        return np.linspace(lo, hi, 51)
    return None


def interval_mass(dist, e):
    # Survival-function differences avoid cancellation in the right tail.
    cdf, sf = dist.cdf(e), dist.sf(e)
    return np.maximum(0., np.where(cdf[:-1] > .5, sf[:-1] - sf[1:], np.diff(cdf)))


def num(x):
    return f'{x:.6g}'


def choices(template, p):
    """(labels, exact probabilities, edges or None) for the fixed choices of this template."""
    dist, kind = law(template, p)
    if kind == 'levels':
        energy, probs = dist
        if template == 'B4':
            labels = [f'Configuration {c} (energy {fmt(e)} meV)' for c, e in zip('ABC', energy)]
        elif template == 'B1':
            labels = [f'Level j = {j}' for j in range(len(energy))]
        else:
            labels = [f'The level at {fmt(e)} meV' for e in energy]
        return labels, np.asarray(probs), None
    if kind == 'count':
        k = np.arange(POISSON_TOP)
        return [str(x) for x in k] + [f'{POISSON_TOP} or more'], np.r_[dist.pmf(k), dist.sf(POISSON_TOP - 1)], None
    if kind == 'binomial':
        k = np.arange(p['N'] + 1)
        return [str(x) for x in k], dist.pmf(k), None
    e = edges(template)
    u = unit(template)
    labels = []
    for lo, hi in zip(e[:-1], e[1:]):
        if np.isneginf(lo):
            labels.append(f'below {num(hi)} {u}')
        elif np.isposinf(hi):
            labels.append(f'{num(lo)} {u} or more')
        else:
            labels.append(f'from {num(lo)} to {num(hi)} {u}')
    return labels, interval_mass(dist, e), e
