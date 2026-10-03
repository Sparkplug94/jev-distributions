"""Exact requests for Experiments 1-3, in the form of the TypeSafe tutorials.

Every request: state = plain text; instructions = one question; criteria = {option text: ""}.
No request tells Jev to give a probability distribution.

Experiment 1 (calibration): the scenario; the measurement question; the fixed answer bins.
Experiment 2 (family): the scenario and its question; which distribution fits the answer; 10 names.
Experiment 3 (parameters): Experiment 2's question and Jev's own top answer are appended to the
state (autoregression); one question per native parameter of that family, on fixed grids.
"""
import numpy as np

from jev import core, families as fam, physics as ph

FAMILY_QUESTION = 'Which distribution is appropriate for the answer to this question?'


def choice(instructions, labels):
    assert len(set(labels)) == len(labels), labels
    return dict(type='choice', instructions=instructions, criteria={label: '' for label in labels})


def scenario(setting):
    return ph.TEMPLATES[setting['template']][0].format(**setting['parameters'])


def question(setting):
    return ph.question(setting['template'], setting['parameters'])


def exp1(setting):
    return core.request(setting['id'], scenario(setting), dict(answer=choice(question(setting), setting['labels'])),
                        template=setting['template'], family=setting['family'])


def menu_order(setting):
    """A fixed shuffled menu order per setting (seeded by its id), recorded in the request."""
    seed = int.from_bytes(setting['id'].encode(), 'little') % 2**32
    return [fam.ORDER[i] for i in np.random.default_rng(seed).permutation(len(fam.ORDER))]


def exp2(setting):
    order = menu_order(setting)
    state = f'{scenario(setting)} {question(setting)}'
    return core.request(setting['id'], state, dict(family=choice(FAMILY_QUESTION, [fam.LABEL[f] for f in order])),
                        template=setting['template'], family=setting['family'], menu=order)


def exp3(setting, chosen):
    """Parameter questions for the family Jev ranked first in Experiment 2."""
    t, p = setting['template'], setting['parameters']
    state = f'{scenario(setting)} {question(setting)}\n{FAMILY_QUESTION} {fam.LABEL[chosen]}.'
    questions, grids = {}, {}
    for name, values, text, unit in fam.specs(t, p, chosen):
        labels = [fam.value_label(v) for v in values]
        questions[name] = choice(f'For that {fam.LABEL[chosen]} distribution, what is {text}{unit}?', labels)
        grids[name] = values.tolist()
    return core.request(setting['id'], state, questions, template=t, family=setting['family'], chosen=chosen, grids=grids)
