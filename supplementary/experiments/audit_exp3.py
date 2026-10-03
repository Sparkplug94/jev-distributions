"""Validity check of Experiment 3 (offline; no requests): TV split by how the scenario gives each native parameter.

    python -m supplementary.experiments.audit_exp3
Writes data/audit/exp3_split.json. PARAMETER records how the scenario gives each native parameter asked in
Experiment 3, with the classes of CENTRE in experiments/audit.py without 'levels' (Boltzmann kT and the Gamma
shape count as physics). The classifications are judgments made by reading each template in jev/physics.py.
"""
import numpy as np

from experiments import audit
from figures import common as cm
from jev import core

PARAMETER = {}
for t in ('G1', 'G2', 'G3', 'G4', 'G5'):
    PARAMETER[t] = dict(mean='written', sd='physics')
for t in ('L1', 'L3'):
    PARAMETER[t] = dict(center='written', hwhm='written')
PARAMETER['L4'] = dict(center='written', hwhm='one_step')
for t in ('L2', 'L5'):
    PARAMETER[t] = dict(center='written', hwhm='physics')
for t in ('B1', 'B2', 'B3', 'B4', 'B5'):
    PARAMETER[t] = dict(kT='physics')
for t in ('M1', 'M2', 'M3', 'M4', 'M5'):
    PARAMETER[t] = dict(a='physics')
for t in ('E1', 'E2', 'E3', 'E4', 'E5'):
    PARAMETER[t] = dict(shape='physics', theta='physics')
PARAMETER['X3'] = dict(rate='written')
for t in ('X1', 'X2', 'X4', 'X5'):
    PARAMETER[t] = dict(rate='one_step')
for t in ('P1', 'P2', 'P3', 'P4', 'P5'):
    PARAMETER[t] = dict(mean='one_step')
for t in ('I1', 'I3', 'I4', 'I5'):
    PARAMETER[t] = dict(N='written', p='written')
PARAMETER['I2'] = dict(N='written', p='one_step')
for t in ('R1', 'R2', 'R3', 'R4', 'R5'):
    PARAMETER[t] = dict(sigma='physics')
for t in ('U1', 'U2', 'U3', 'U4', 'U5'):
    PARAMETER[t] = dict(lower='written', upper='written')


def exp3_split():
    """Experiment 3 TV for templates whose parameters are all written or one step, against the rest."""
    rows = cm.rows('exp3')['settings']
    out = {}
    for name, test in (('given', lambda t: set(PARAMETER[t].values()) <= {'written', 'one_step'}),
                       ('physics', lambda t: 'physics' in PARAMETER[t].values())):
        r = [x for x in rows if test(x['template'])]
        out[name] = dict(templates=sorted({x['template'] for x in r}), settings=len(r),
                         **{k: float(np.mean([x[k] for x in r])) for k in ('tv_direct', 'tv_mixture', 'tv_map')})
    return out


if __name__ == '__main__':
    result = exp3_split()
    core.write_json(audit.FOLDER / 'exp3_split.json', result)
    print(core.dumps(result))
