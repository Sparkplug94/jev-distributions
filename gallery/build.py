"""Static spot-check gallery: every request of Experiments 1-4, its response and a small theory-vs-Jev chart.

    python -m gallery.build
Writes gallery/index.html and one page per experiment. Everything shown is read from the
frozen manifests, the raw responses and the results files; nothing is recomputed by hand.
"""
import html
import json

import numpy as np

from jev import cohort, core, families as fam, physics as ph

OUT = core.ROOT / 'gallery'
INK, ORANGE, GREEN, MUTED = '#172c40', '#de7938', '#279580', '#536576'
CSS = '''body{margin:0;background:#faf9f6;color:#172c40;font:14px/1.45 system-ui,sans-serif}
main{max-width:1100px;margin:auto;padding:20px 16px}h1{font-size:24px}h2{font-size:18px;margin-top:28px}
nav a{margin-right:12px}.card{background:#fff;border:1px solid #d9dde1;border-radius:6px;padding:10px 14px;margin:10px 0;
display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:12px}.card pre{white-space:pre-wrap;font-size:12px;margin:4px 0;
background:#f4f5f6;padding:6px;border-radius:4px;max-height:260px;overflow:auto}.meta{color:#536576;font-size:12px}
.key{font-weight:600}details summary{cursor:pointer;color:#2465b0}@media(max-width:760px){.card{grid-template-columns:1fr}}'''


def svg(series, labels=None, height=110, width=330):
    """Small line chart of several probability vectors over the answer choices."""
    n = len(series[0][1])
    top = max(max(v) for _, v, _ in series) or 1
    xs = np.linspace(8, width - 8, n) if n > 1 else np.array([width / 2])
    out = [f'<svg viewBox="0 0 {width} {height + 18}" width="{width}" role="img">',
           f'<line x1="8" y1="{height}" x2="{width - 8}" y2="{height}" stroke="#c5cbd1"/>']
    for name, v, (color, dash) in series:
        pts = ' '.join(f'{x:.1f},{height - 4 - (height - 12) * y / top:.1f}' for x, y in zip(xs, v))
        dasharray = ' stroke-dasharray="4 3"' if dash else ''
        out.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="1.6"{dasharray}/>')
    x = 8
    for name, _, (color, dash) in series:
        out.append(f'<text x="{x}" y="{height + 14}" font-size="10" fill="{color}">{html.escape(name)}</text>')
        x += 9 + 6 * len(name)
    out.append(f'<text x="{width - 8}" y="10" font-size="9" fill="{MUTED}" text-anchor="end">max {top:.2f}</text>')
    if labels:
        out.append(f'<text x="8" y="{height + 14}" font-size="9" fill="{MUTED}" dx="{x}">{html.escape(labels)}</text>')
    return ''.join(out) + '</svg>'


def prompt_block(payload):
    """The exact request, with the choices folded away."""
    shown = json.loads(core.dumps(payload))
    choices = {}
    for name, q in shown['questions'].items():
        choices[name] = q.pop('criteria')
    text = html.escape(core.dumps(shown))
    folded = ''.join(f'<details><summary>{html.escape(n)}: {len(c)} choices</summary><pre>{html.escape(core.dumps(c))}</pre></details>'
                     for n, c in choices.items())
    return f'<pre>{text}</pre>{folded}'


def response_block(raw, keys_by_question, top=8):
    parts = []
    for name, keys in keys_by_question.items():
        probs = raw['response']['answers'][name]['probabilities']
        best = sorted(probs.items(), key=lambda kv: -kv[1])[:top]
        parts.append(f'<div class="meta"><span class="key">{html.escape(name)}</span> top answers: ' +
                     ', '.join(f'{html.escape(keys.get(k, k))} ({v:.2f})' for k, v in best) + '</div>')
    return ''.join(parts)


def page(name, title, intro, cards):
    body = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(title)}</title><style>{CSS}</style></head><body><main><nav><a href="index.html">Gallery index</a></nav>'
            f'<h1>{html.escape(title)}</h1><p>{intro}</p>' + ''.join(cards) + '</main></body></html>')
    (OUT / f'{name}.html').write_text(body)


def exp1_cards(settings):
    folder = core.DATA / 'exp1'
    res = {r['id']: r for r in core.read(folder / 'results.json')['settings']}
    cards = []
    for c in core.read(folder / 'manifest.json')['cases']:
        s, r, raw = settings[c['id']], res[c['id']], core.read(folder / 'raw' / f'{c["id"]}.json')
        labels = c['payload']['questions']['answer']['criteria']
        chart = svg([('theory', s['expected'], (INK, True)), ('Jev', r['q'], (ORANGE, False))])
        cards.append(f'<div class="card" id="{c["id"]}"><div><div class="meta"><span class="key">{c["id"]}</span> · '
                     f'{ph.FAMILIES[s["family"]]} · TV {r["tv"]:.3f} · model {raw["response"].get("model")}</div>'
                     f'{prompt_block(c["payload"])}{response_block(raw, {"answer": labels})}</div><div>{chart}</div></div>')
    return cards


def exp2_cards(settings):
    folder = core.DATA / 'exp2'
    res = {r['id']: r for r in core.read(folder / 'results.json')['settings']}
    cards = []
    for c in core.read(folder / 'manifest.json')['cases']:
        s, r, raw = settings[c['id']], res[c['id']], core.read(folder / 'raw' / f'{c["id"]}.json')
        truth = [1. if f == s['family'] else 0. for f in fam.ORDER]
        chart = svg([('true family', truth, (INK, True)), ('Jev', r['probabilities'], (ORANGE, False))],
                    labels=' '.join(fam.ORDER))
        cards.append(f'<div class="card" id="{c["id"]}"><div><div class="meta"><span class="key">{c["id"]}</span> · true family '
                     f'{ph.FAMILIES[s["family"]]} · Jev top {", ".join(ph.FAMILIES[t] for t in r["top"])} · probability on the true family '
                     f'{r["correct_probability"]:.2f}</div>{prompt_block(c["payload"])}'
                     f'{response_block(raw, {"family": c["payload"]["questions"]["family"]["criteria"]})}</div><div>{chart}'
                     f'<div class="meta">x axis: {" ".join(fam.ORDER)} (fixed order; the menu shown to Jev was shuffled)</div></div></div>')
    return cards


def exp3_cards(settings):
    folder = core.DATA / 'exp3'
    res = {r['id']: r for r in core.read(folder / 'results.json')['settings']}
    cards = []
    for c in core.read(folder / 'manifest.json')['cases']:
        s, r, raw = settings[c['id']], res[c['id']], core.read(folder / 'raw' / f'{c["id"]}.json')
        series = [('theory', s['expected'], (INK, True))]
        if r['mixture'] is not None:
            series.append(('mixture', r['mixture'], (GREEN, False)))
        truth = r.get('truth', {})
        params = ', '.join(f'{k}: MAP {v:.4g}' + (f' (true {truth[k]:.4g})' if k in truth else '') for k, v in r['map_parameters'].items())
        keys = {q: c['payload']['questions'][q]['criteria'] for q in c['payload']['questions']}
        cards.append(f'<div class="card" id="{c["id"]}"><div><div class="meta"><span class="key">{c["id"]}</span> · chosen family '
                     f'{ph.FAMILIES[c["chosen"]]} (true {ph.FAMILIES[s["family"]]}) · TV mixture {r["tv_mixture"]:.3f}, MAP {r["tv_map"]:.3f}, '
                     f'direct {r["tv_direct"]:.3f}</div><div class="meta">{html.escape(params)}</div>{prompt_block(c["payload"])}'
                     f'{response_block(raw, keys, top=5)}</div><div>{svg(series)}</div></div>')
    return cards


def exp4_cards(settings):
    folder = core.DATA / 'exp4'
    cards = []
    steps = sorted(p.name for p in folder.iterdir() if p.is_dir())
    requests = {}
    for step in steps:
        for c in core.read(folder / step / 'manifest.json')['cases']:
            requests.setdefault(c['id'], []).append((step, c))
    for t in core.read(folder / 'trajectories.json'):
        s = settings[t['setting']]
        series = [('theory', s['expected'], (INK, True))]
        if t.get('probabilities'):
            series.append(('program', t['probabilities'], (ORANGE, False)))
        history = ' → '.join(h['action'] for h in t['history'])
        blocks = []
        for step, c in requests[t['id']]:
            raw = core.read(folder / step / 'raw' / f'{c["id"]}.json')
            q = next(iter(c['payload']['questions']))
            blocks.append(f'<details><summary>{step} request and response</summary>{prompt_block(c["payload"])}'
                          f'{response_block(raw, {q: c["payload"]["questions"][q]["criteria"]}, top=5)}</details>')
        params = ', '.join(f'{d["parameter"]} = {d["value"]:.6g}' for d in t['parameter_decisions'])
        cards.append(f'<div class="card" id="{t["id"]}"><div><div class="meta"><span class="key">{t["id"]}</span> · '
                     f'{ph.FAMILIES[s["family"]]} · TV {t["tv"]:.3f} · {html.escape(t["failure"] or "usable")}</div>'
                     f'<pre>{html.escape(t["program"])}\nsteps: {html.escape(history)}\n{html.escape(params)}</pre>{"".join(blocks)}</div>'
                     f'<div>{svg(series)}</div></div>')
    return cards


def main():
    settings = {s['id']: s for s in cohort.load()}
    pages = [('exp1', 'Experiment 1 · Naive calibration', 'Scenario and question; Jev answers on fixed bins. Chart: exact bin masses (dashed) and Jev.', exp1_cards),
             ('exp2', 'Experiment 2 · Family recognition', 'Which distribution fits the answer. Chart: the true family (dashed) and Jev’s probabilities.', exp2_cards),
             ('exp3', 'Experiment 3 · Autoregressive parameters', 'Jev’s top family from Experiment 2, then its native parameters. Chart: theory (dashed) and the weighted mixture.', exp3_cards),
             ('exp4', 'Experiment 4 · Grammar', 'Every construction step of every trajectory. Chart: theory (dashed) and the normalized program where usable.', exp4_cards)]
    links = []
    for name, title, intro, fn in pages:
        cards = fn(settings)
        page(name, title, intro, cards)
        links.append(f'<li><a href="{name}.html">{html.escape(title)}</a> — {len(cards)} records</li>')
    index = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
             f'<title>Jev Request Gallery</title><style>{CSS}</style></head><body><main><h1>Jev request gallery</h1>'
             f'<p>Every request of Experiments 1-4 (model {core.MODEL}), its exact JSON, the response and a small chart. '
             f'Experiment 5 is an offline analysis of Experiment 1 and sends no requests. The Experiment 6 and 7 '
             f'requests and responses are in data/exp6, data/exp7 and data/exp7c.</p><ul>{"".join(links)}</ul></main></body></html>')
    (OUT / 'index.html').write_text(index)
    print('gallery written:', [l.split('— ')[1].split('<')[0] for l in links])


if __name__ == '__main__':
    main()
