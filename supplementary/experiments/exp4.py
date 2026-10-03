"""Experiment 4, grammar: Jev builds a weight program, one constructor per request.

    python -m supplementary.experiments.exp4 run
Cohort: draw 0 of every template (50 settings) x two menu orders = 100 trajectories.
Each step freezes its requests in data/exp4/<step>/manifest.json before sending them;
a step's requests depend only on earlier responses, so a rerun resumes exactly.
The top choice is applied (ties -> first tied option in the presented order).
"""
import argparse

import numpy as np
from scipy.integrate import IntegrationWarning

from experiments import requests as rq
from jev import cohort, core, grammar as gm

FOLDER = core.DATA / 'exp4'


def trajectories():
    settings = [s for s in cohort.load() if s['draw'] == 0]
    return [dict(id=f'{s["id"]}_{order}', setting=s['id'], template=s['template'], order=order, ast=None,
                 parameters=[], history=[], parameter_decisions=[], failure=None)
            for s in settings for order in ('forward', 'reverse')]


def ordered(items, order):
    return items if order == 'forward' else list(reversed(items))


def action_request(tr, setting):
    options = ordered(list(gm.menu(tr).items()), tr['order'])
    q = rq.choice(gm.ACTION_QUESTION, [f'{k}: {v}' for k, v in options])
    return core.request(tr['id'], gm.state(tr, setting), dict(action=q), actions=[k for k, _ in options])


def parameter_request(tr, setting, slot):
    values = gm.POSITIVE_GRID if slot['kind'] == 'positive' else gm.SIGNED_GRID
    values = ordered(list(values), tr['order'])
    q = rq.choice(f'What is the value of {slot["name"]} in the program?', [f'{v:.6g}' for v in values])
    return core.request(tr['id'], gm.state(tr, setting), dict(parameter=q), values=[float(v) for v in values])


def step(folder, requests):
    core.freeze(folder, requests, experiment='exp4 grammar', step=folder.name)
    core.run(folder)
    return {r['id']: core.answers(folder, r, next(iter(r['payload']['questions'])))[0] for r in requests}


def run():
    settings = {s['id']: s for s in cohort.load()}
    trs = trajectories()
    for n in range(gm.MAX_NODES):
        pending = [tr for tr in trs if gm.hole(tr['ast']) is not None]
        if not pending:
            break
        requests = [action_request(tr, settings[tr['setting']]) for tr in pending]
        answers = step(FOLDER / f'node-{n + 1:02d}', requests)
        for tr, r in zip(pending, requests):
            w = answers[tr['id']]
            gm.apply(tr, r['actions'][int(np.argmax(w))])
    for tr in trs:
        if gm.hole(tr['ast']) is not None:
            tr['failure'] = 'node_limit_incomplete'
    for k in range(gm.MAX_PARAMETERS):
        pending = [tr for tr in trs if not tr['failure'] and k < len(tr['parameters'])]
        if not pending:
            break
        requests = [parameter_request(tr, settings[tr['setting']], tr['parameters'][k]) for tr in pending]
        answers = step(FOLDER / f'parameter-{k + 1}', requests)
        for tr, r in zip(pending, requests):
            w = answers[tr['id']]
            tr['parameter_decisions'].append(dict(parameter=tr['parameters'][k]['name'], value=r['values'][int(np.argmax(w))]))
    for tr in trs:
        s = settings[tr['setting']]
        tr['program'] = 'lambda x: ' + gm.render(tr['ast'])
        if not tr['failure']:
            try:
                q = gm.normalize(tr, s, {d['parameter']: d['value'] for d in tr['parameter_decisions']})
                tr['probabilities'] = q.tolist()
                tr['tv'] = core.tv(q, s['expected'])
            except (ValueError, FloatingPointError, OverflowError, ZeroDivisionError, IntegrationWarning) as exc:
                tr['failure'] = f'{type(exc).__name__}: {str(exc)[:120]}'
        if tr['failure']:
            tr['tv'] = 1.
    core.write_json(FOLDER / 'trajectories.json', trs)
    print(f'{sum(not t["failure"] for t in trs)} of {len(trs)} programs usable; mean TV {np.mean([t["tv"] for t in trs]):.3f}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('command', choices=['run'])
    ap.parse_args()
    run()
