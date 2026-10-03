"""Requests, the Jev API client, and shared statistics.

Every experiment that sends requests writes data/<experiment>/manifest.json (frozen requests, each
with the SHA-256 of its exact payload) and data/<experiment>/raw/<id>.json (the response);
Experiment 4 writes one such folder per construction step.
A run resumes from saved responses and refuses to reuse a response whose request changed.
The API client is adapted from an earlier version of this project (not included).
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import time
import urllib.error
import urllib.request

import numpy as np
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
ENDPOINT = 'https://api.typesafe.ai/v1/systemone'
MODEL = 'jev-1.13.0'
BOOT_SEED = 20260930
BOOT_N = 2000


def dumps(value):
    return json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(dumps(value) + '\n')
    tmp.replace(path)


def read(path):
    return json.loads(Path(path).read_text())


def digest(value):
    return hashlib.sha256(dumps(value).encode()).hexdigest()


def request(cid, state, questions, **meta):
    payload = dict(model=MODEL, state=state, questions=questions)
    return dict(id=cid, **meta, payload=payload, request_sha256=digest(payload))


def freeze(folder, cases, **meta):
    """Write the manifest once; afterwards it must be identical."""
    path = Path(folder) / 'manifest.json'
    data = dict(model=MODEL, **meta, cases=cases)
    if path.exists():
        if read(path) != json.loads(dumps(data)):
            raise ValueError(f'Frozen manifest changed: {path}')
    else:
        write_json(path, data)
    return data


def weights(answer, keys):
    """Validated probabilities in key order. Sums within [0.98, 1.02] are renormalized."""
    if answer.get('type') != 'choice':
        raise ValueError('answer is not a Choice')
    values = answer.get('probabilities', {})
    if set(values) != set(keys):
        raise ValueError('missing or extra probability keys')
    p = np.array([values[k] for k in keys], float)
    if not np.isfinite(p).all() or (p < 0).any() or (p > 1).any():
        raise ValueError('probabilities outside [0, 1]')
    s = p.sum()
    if not .98 <= s <= 1.02:
        raise ValueError(f'probabilities sum to {s:.6g}')
    return p / s


def api_key():
    env = dotenv_values(ROOT / '.env')
    key = os.environ.get('TYPESAFE_API_KEY') or env.get('TYPESAFE_API_KEY') or env.get('jev-api-key')
    if not key:
        raise RuntimeError('Set TYPESAFE_API_KEY or jev-api-key in .env')
    return key


def call_api(case, key):
    started = time.monotonic()
    attempts = []

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        # Never forward the authorization header to a different endpoint.
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None
    opener = urllib.request.build_opener(NoRedirect())
    for attempt in range(5):
        req = urllib.request.Request(ENDPOINT, data=dumps(case['payload']).encode(), method='POST',
                                     headers={'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'})
        try:
            with opener.open(req, timeout=90) as response:
                raw = json.loads(response.read())
            attempts.append({'status': 200})
            return dict(case_id=case['id'], request_sha256=case['request_sha256'],
                        timestamp=datetime.now(timezone.utc).isoformat(), response=raw,
                        latency_seconds=time.monotonic() - started, attempts=attempts)
        except urllib.error.HTTPError as error:
            attempts.append({'status': error.code})
            if error.code not in (429, 500, 502, 503, 504, 520, 529) or attempt == 4:
                # Do not log bodies or headers that might echo credentials.
                raise RuntimeError(f'API HTTP {error.code}, case {case["id"]}') from None
            retry = error.headers.get('Retry-After', '')
            time.sleep(min(30., float(retry)) if retry.isdigit() else 2 ** attempt)
        except (urllib.error.URLError, TimeoutError) as error:
            attempts.append({'status': type(error).__name__})
            if attempt == 4:
                raise RuntimeError(f'network failure, case {case["id"]}: {type(error).__name__}') from None
            time.sleep(2 ** attempt)


def run(folder, workers=6, limit=None):
    """Send every pending request of a frozen manifest; resume from saved responses."""
    folder = Path(folder)
    manifest = read(folder / 'manifest.json')
    rawdir = folder / 'raw'
    rawdir.mkdir(exist_ok=True)
    pending = []
    for case in manifest['cases'][:limit]:
        path = rawdir / f'{case["id"]}.json'
        if path.exists():
            if read(path)['request_sha256'] != case['request_sha256']:
                raise RuntimeError(f'saved response belongs to a different request: {case["id"]}')
        else:
            pending.append(case)
    print(f'{folder.name}: {len(pending)} requests pending', flush=True)
    if not pending:
        return
    key = api_key()
    errors = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(call_api, case, key): case for case in pending}
        for i, future in enumerate(as_completed(futures), 1):
            case = futures[future]
            try:
                write_json(rawdir / f'{case["id"]}.json', future.result())
            except Exception as error:
                errors.append(dict(case_id=case['id'], error=str(error)))
            if i % 100 == 0 or i == len(pending):
                print(f'  {i}/{len(pending)} done, {len(errors)} failed', flush=True)
    write_json(folder / 'run-errors.json', errors)
    if errors:
        raise RuntimeError(f'{len(errors)} requests failed; rerun to resume')


def answers(folder, case, question='answer'):
    """Validated probabilities for one question of one saved response (key order of the request)."""
    raw = read(Path(folder) / 'raw' / f'{case["id"]}.json')
    assert raw['request_sha256'] == case['request_sha256']
    keys = list(case['payload']['questions'][question]['criteria'])
    return weights(raw['response']['answers'][question], keys), raw


# ---------------- statistics ----------------

def tv(q, p):
    return .5 * float(np.abs(np.asarray(q, float) - np.asarray(p, float)).sum())


def bootstrap(values, strata, n=BOOT_N, seed=BOOT_SEED):
    """Mean and 95% percentile interval; settings resampled within strata (templates).

    `values` may be a 1-D array (one value per setting) or a dict of such arrays, which are
    resampled with the same draws, so paired differences stay paired."""
    single = not isinstance(values, dict)
    arrays = {'v': np.asarray(values, float)} if single else {k: np.asarray(v, float) for k, v in values.items()}
    strata = np.asarray(strata)
    groups = [np.flatnonzero(strata == s) for s in sorted(set(strata.tolist()))]
    rng = np.random.default_rng(seed)
    draws = {k: np.empty(n) for k in arrays}
    for b in range(n):
        idx = np.concatenate([g[rng.integers(0, len(g), len(g))] for g in groups])
        for k, a in arrays.items():
            draws[k][b] = a[idx].mean()
    out = {k: dict(mean=float(a.mean()), lower=float(np.quantile(draws[k], .025)),
                   upper=float(np.quantile(draws[k], .975))) for k, a in arrays.items()}
    return out['v'] if single else (out, draws)


def read_value(value):
    """The JSON round trip of a value, for comparing with a saved file."""
    return json.loads(dumps(value))
