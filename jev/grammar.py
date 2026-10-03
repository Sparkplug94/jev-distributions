"""Experiment 4: a bounded grammar in which Jev builds a weight program one constructor at a time.

Adapted from an earlier version of this project (not included) with two changes: no guidance paragraph, and normalization over
the answer choices of the template (the same bins as Experiment 1), not over the true support.
The state gives the task in three sentences and a worked Laplace example (not one of the ten
families). Everything else Jev sees is its own earlier choices.
"""
import copy
import warnings

import numpy as np
from scipy.integrate import quad, IntegrationWarning
from scipy.special import gamma, gammaln

from jev import physics as ph

OPS = dict(add=2, subtract=2, multiply=2, divide=2, power=2, exp=1, log=1, negate=1, square=1, sqrt=1,
           factorial=1, log_factorial=1)
DESCRIPTIONS = dict(add='Add two real expressions: a+b.', subtract='Subtract: a-b.', multiply='Multiply: a*b.',
                    divide='Divide: a/b.', power='Power: a^b.', exp='Exponential: exp(a).',
                    log='Natural logarithm: log(a).', negate='Negation: -a.', square='Square: a^2.',
                    sqrt='Square root: sqrt(a).', factorial='Factorial of a nonnegative integer expression: a!.',
                    log_factorial='Natural logarithm of factorial: log(a!), for a nonnegative integer.')
TASK = ('Write a program w(x) whose value is proportional to how likely each possible answer x to the question is. '
        'Code evaluates w on the possible answers and normalizes. The program is built one constructor at a time; '
        'parameters p0, p1, p2 that you introduce receive numerical values in later questions.')
ACTION_QUESTION = 'Choose the constructor that fills the first remaining hole ?[Real] in the program so far.'
MAX_NODES = 39
MAX_PARAMETERS = 3
POSITIVE_GRID = np.geomspace(1e-8, 1e8, 129)
SIGNED_GRID = np.r_[-np.geomspace(1e8, 1e-8, 61), 0, np.geomspace(1e-8, 1e8, 61)]


def variable(template, p):
    if template[0] == 'B':
        text = 'x: the energy, in meV, of one listed level.'
        return text + (' g: the number of distinct states at that level.' if template == 'B3' else '')
    if template[0] in 'PI':
        return 'x: the count asked for in the question.'
    return f'x: the numeric answer to the question, in {ph.unit(template)}.'


def hole(ast, path=()):
    if ast is None:
        return path
    for i, a in enumerate(ast.get('args', [])):
        h = hole(a, path + (i,))
        if h is not None:
            return h
    return None


def sethole(ast, path, node):
    if not path:
        return node
    out = copy.deepcopy(ast)
    cur = out
    for i in path[:-1]:
        cur = cur['args'][i]
    cur['args'][path[-1]] = node
    return out


def render(ast):
    if ast is None:
        return '?[Real]'
    op, args = ast['op'], [render(a) for a in ast.get('args', [])]
    if op == 'param':
        return ast['name']
    if op == 'constant':
        return str(ast['value'])
    if op in ('x', 'g'):
        return op
    if op in ('add', 'subtract', 'multiply', 'divide', 'power'):
        return '(' + args[0] + dict(add='+', subtract='-', multiply='*', divide='/', power='^')[op] + args[1] + ')'
    return f'{op}({args[0]})'


def menu(tr):
    m = dict(x='The variable x.', zero='Constant 0.', one='Constant 1.', two='Constant 2.')
    if tr['template'] == 'B3':
        m['g'] = 'The number of distinct states g at the level x.'
    if len(tr['parameters']) < MAX_PARAMETERS:
        m['new_positive_parameter'] = 'Introduce a new positive real parameter.'
        m['new_real_parameter'] = 'Introduce a new signed real parameter.'
    for s in tr['parameters']:
        m['use_' + s['name']] = f'Reuse parameter {s["name"]}.'
    m.update(DESCRIPTIONS)
    return m


def apply(tr, action):
    if action.startswith('new_'):
        name = f'p{len(tr["parameters"])}'
        tr['parameters'].append(dict(name=name, kind='positive' if 'positive' in action else 'real'))
        node = dict(op='param', name=name)
    elif action.startswith('use_'):
        node = dict(op='param', name=action[4:])
    elif action in ('zero', 'one', 'two'):
        node = dict(op='constant', value=dict(zero=0, one=1, two=2)[action])
    elif action in OPS:
        node = dict(op=action, args=[None] * OPS[action])
    else:
        node = dict(op=action)
    path = hole(tr['ast'])
    tr['ast'] = sethole(tr['ast'], path, node)
    tr['history'].append(dict(step=len(tr['history']) + 1, action=action, partial_program='lambda x: ' + render(tr['ast'])))


def evaluate(ast, x, theta, g=1.):
    op = ast['op']
    if op == 'x':
        v = x
    elif op == 'g':
        v = g
    elif op == 'constant':
        v = ast['value']
    elif op == 'param':
        v = theta[ast['name']]
    else:
        a = [evaluate(t, x, theta, g) for t in ast['args']]
        with np.errstate(all='raise', under='ignore'):
            if op == 'add':
                v = a[0] + a[1]
            elif op == 'subtract':
                v = a[0] - a[1]
            elif op == 'multiply':
                v = a[0] * a[1]
            elif op == 'divide':
                v = a[0] / a[1]
            elif op == 'power':
                v = np.power(float(a[0]), float(a[1]))
            elif op == 'exp':
                v = np.exp(a[0])
            elif op == 'log':
                v = np.log(a[0])
            elif op == 'negate':
                v = -a[0]
            elif op == 'square':
                v = a[0] * a[0]
            elif op == 'sqrt':
                v = np.sqrt(a[0])
            else:
                if a[0] < 0 or abs(a[0] - round(a[0])) > 1e-9:
                    raise ValueError('factorial_domain')
                v = gamma(a[0] + 1) if op == 'factorial' else gammaln(a[0] + 1)
    if not np.isfinite(v) or abs(v) > 1e250:
        raise ValueError('nonfinite_or_overflow')
    return float(v)


def normalize(tr, setting, theta):
    """Probabilities of the completed program on the template's answer choices."""
    t, p, ast = setting['template'], setting['parameters'], tr['ast']

    def w(x, g=1.):
        v = evaluate(ast, x, theta, g)
        if v < 0:
            raise ValueError('negative_weight')
        return v
    if t[0] == 'B':
        (energy, _), _ = ph.law(t, p)
        g = p['degeneracies'] if t == 'B3' else [1] * len(energy)
        q = np.array([w(float(e), float(gi)) for e, gi in zip(energy, g)])
    elif t[0] == 'I':
        q = np.array([w(float(k)) for k in range(ph.BINOMIAL_N + 1)])
    elif t[0] == 'P':
        head = [w(float(k)) for k in range(ph.POISSON_TOP)]
        tail, k, stable = 0., ph.POISSON_TOP, 0
        while stable < 4:
            if k > 20000:
                raise ValueError('count_tail_not_converged')
            block = sum(w(float(j)) for j in range(k, k + 64))
            tail += block
            stable = stable + 1 if block <= 1e-10 * (sum(head) + tail) else 0
            k += 64
        q = np.array(head + [tail])
    else:
        e = ph.edges(t)
        q = []
        with warnings.catch_warnings():
            warnings.simplefilter('error', IntegrationWarning)
            for lo, hi in zip(e[:-1], e[1:]):
                mass, err = quad(w, lo, hi, epsabs=1e-12, epsrel=1e-8, limit=200)
                if not np.isfinite(mass) or err > max(1e-9, 1e-5 * abs(mass)):
                    raise ValueError('integration_error')
                q.append(mass)
        q = np.array(q)
    total = q.sum()
    if not np.isfinite(total) or total <= 0:
        raise ValueError('zero_or_invalid_normalizer')
    return q / total


def state(tr, setting):
    """The request state as plain text: scenario, question, task, worked example, Jev's choices so far."""
    t, p = setting['template'], setting['parameters']
    lines = [ph.TEMPLATES[t][0].format(**p), f'Question: {ph.question(t, p)}', '', f'Task: {TASK}', variable(t, p), '',
             EXAMPLE_TEXT, '', f'Program so far: lambda x: {render(tr["ast"])}']
    if tr['history']:
        lines.append('Your choices so far: ' + ', '.join(h['action'] for h in tr['history']) + '.')
    if tr['parameters']:
        lines.append('Parameters introduced: ' + ', '.join(
            f'{s["name"]} ({"positive" if s["kind"] == "positive" else "signed"})' for s in tr['parameters']) + '.')
    if tr['parameter_decisions']:
        lines.append('Parameter values chosen: ' + ', '.join(f'{d["parameter"]} = {d["value"]:.6g}' for d in tr['parameter_decisions']) + '.')
    return '\n'.join(lines)


# ---------------- worked example: a Laplace law, not one of the ten families ----------------
EXAMPLE_ACTIONS = ['exp', 'negate', 'sqrt', 'square', 'subtract', 'x', 'new_real_parameter']


def make_example():
    tr = dict(template='example', ast=None, parameters=[], history=[], parameter_decisions=[])
    for action in EXAMPLE_ACTIONS:
        assert action in menu(tr)
        apply(tr, action)
    return dict(
        role='A completed demonstration of the workflow on a different problem. It is not information about the current scenario.',
        scenario='A signed sensor readout x in mm follows a Laplace distribution with unknown mean mu and known scale b = 1 mm. Calibration readings are [-1, 0, 1, 2, 3] mm.',
        question='What readout x, in mm, will the next measurement show?',
        variable='x: the numeric answer, in mm.',
        construction_steps=tr['history'],
        completed_program='lambda x: ' + render(tr['ast']),
        note='abs(a) is written sqrt(square(a)) with the available constructors.',
        parameters=['p0 (signed)'],
        parameter_question='What is the value of p0 in the program?',
        parameter_answer='1, the average of the calibration readings.',
        result='w(x) = exp(-|x - 1|); code normalizes it to 0.5 exp(-|x - 1|).')


EXAMPLE = make_example()


def example_text():
    e = EXAMPLE
    steps = '; '.join(f'{s["step"]} {s["action"]} -> {s["partial_program"]}' for s in e['construction_steps'])
    return '\n'.join([
        'Worked example (a different problem; not information about this scenario):',
        f'Scenario: {e["scenario"]}', f'Question: {e["question"]}', e['variable'],
        f'Construction steps: {steps}.', f'Completed program: {e["completed_program"]} ({e["note"]})',
        f'Parameter question: {e["parameter_question"]} Answer: {e["parameter_answer"]}', f'Result: {e["result"]}'])


EXAMPLE_TEXT = example_text()
