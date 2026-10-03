"""Experiment 5 (offline): can mode preference plus edge effects describe Jev's errors?

    python -m supplementary.experiments.exp5
Uses Experiment 1's direct answers only. Group averages of percentile profiles; one-weight fit
of the right-skewed group from the boundary-mode and symmetric groups. Sensitivity: 10 and 40
percentile bins, and a leave-one-family-out refit.
"""
import numpy as np

from jev import cohort, core, shape

FOLDER = core.DATA / 'exp5'


def profiles(bins=shape.BINS):
    settings = {s['id']: s for s in cohort.load()}
    rows = core.read(core.DATA / 'exp1/results.json')['settings']
    out = []
    for r in rows:
        s = settings[r['id']]
        g = shape.group(s['template'], s['parameters'])
        if g is None:
            continue
        out.append(dict(id=r['id'], family=s['family'], template=s['template'], group=g,
                        profile=shape.profile(r['q'], s['expected'], bins).tolist()))
    return out


def summarize(rows, drop=()):
    use = [r for r in rows if r['family'] not in drop]
    avg = {g: np.mean([r['profile'] for r in use if r['group'] == g], axis=0) for g in ('boundary', 'symmetric', 'skewed')}
    w, F, red = shape.fit(avg['boundary'], avg['symmetric'], avg['skewed'])
    return avg, w, F, red


def main():
    rows = profiles()
    avg, w, F, red = summarize(rows)
    members = {g: {f: sum(r['group'] == g and r['family'] == f for r in rows) for f in sorted({r['family'] for r in rows})}
               for g in avg}
    members = {g: {f: n for f, n in m.items() if n} for g, m in members.items()}
    sensitivity = dict(bins={b: summarize(profiles(b))[3] for b in (10, 40)},
                       leave_one_family_out={f: summarize(rows, drop=(f,))[3] for f in sorted({r['family'] for r in rows})})
    result = dict(groups={g: dict(n=sum(r['group'] == g for r in rows), families=members[g], mean_profile=avg[g].tolist())
                          for g in avg},
                  boundary_weight=w, fitted_profile=F.tolist(), reduction=red,
                  tv_skewed_to_fit=float(.5 * np.abs(avg['skewed'] - F).sum() / shape.BINS),
                  tv_skewed_to_theory=float(.5 * np.abs(avg['skewed'] - 1).sum() / shape.BINS),
                  sensitivity=sensitivity, settings=rows)
    core.write_json(FOLDER / 'results.json', result)
    print(core.dumps({k: v for k, v in result.items() if k not in ('settings', 'groups', 'fitted_profile')}))
    print({g: v['n'] for g, v in result['groups'].items()}, members)


if __name__ == '__main__':
    main()
