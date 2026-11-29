"""Combine scenario game results into one markdown report. usage: python tools/scn_summary.py DIR OUT.md"""
import glob, json, os, sys
from collections import Counter
d, out = sys.argv[1], sys.argv[2]
runs = sorted((json.load(open(f)) for f in glob.glob(os.path.join(d, '**', 'game-*.json'), recursive=True)), key=lambda r: (r.get('scenario', ''), r['us'], r['seed']))
mark = {1: 'ahead', 0: 'even', -1: 'behind', None: '-'}
L = ['# Test batch', '', f'{len(runs)} games. Version {os.environ.get("BT_VERSION", "")}.', '']
for key in sorted({(r.get('scenario', 'bulge'), r['us']) for r in runs}):
    rs = [r for r in runs if (r.get('scenario', 'bulge'), r['us']) == key]
    L += [f'## {key[0]}, player side: {key[1]}', '', '| Seed | Result | Ahead | Even | Behind |', '|---|---|---|---|---|']
    for r in rs:
        c = r['card']; up = sum(x['r'] == 1 for x in c); dn = sum(x['r'] == -1 for x in c)
        L.append(f"| {r['seed']} | {(r['over'] or {}).get('level', 'unfinished')} | {up} | {len(c)-up-dn} | {dn} |")
    res = Counter((r['over'] or {}).get('level', 'unfinished') for r in rs)
    L += ['', 'Results: ' + ', '.join(f'{k} {v}' for k, v in res.most_common()), '', '| Benchmark | History | Ahead | Even | Behind | Each game |', '|---|---|---|---|---|---|']
    for i, x in enumerate(rs[0]['card'] if rs else []):
        rr = [r['card'][i]['r'] for r in rs]
        L.append(f"| {x['lbl']} | {x['hist']} | {rr.count(1)} | {rr.count(0)} | {rr.count(-1)} | {'; '.join(r['card'][i]['you'] for r in rs)} |")
    if any(r.get('airborne') for r in rs):
        L += ['', '### Airborne divisions', '', 'Turns on carried supply, supply drops received, turns on the surrender count, and fate at the end. "Never cut off" means the division stayed in supply all game.', '',
              '| Seed | ' + ' | '.join(x['lab'] for x in rs[0].get('airborne', [])) + ' |', '|---' * (1 + len(rs[0].get('airborne', []))) + '|']
        for r in rs:
            cells = [f"never cut off; {x['fate']}" if x['firstCut'] is None else f"cut off turn {x['firstCut']}; carried {x['carried']}, drops {x['drops']}, count {x['count']}; {x['fate']}" for x in r.get('airborne', [])]
            L.append(f"| {r['seed']} | " + ' | '.join(cells) + ' |')
        ab = [x for r in rs for x in r.get('airborne', [])]
        L += ['', f"Cut off at some point: {sum(x['firstCut'] is not None for x in ab)} of {len(ab)}. Surrendered: {sum(x['fate'] == 'surrendered' for x in ab)}. Destroyed in battle: {sum(x['fate'] == 'destroyed in battle' for x in ab)}."]
    errs = [(r['seed'], e) for r in rs for e in r['errors']]
    L += ['', f'Script errors: {len(errs)}'] + [f'- seed {s}: {e}' for s, e in errs[:10]] + ['']
open(out, 'w').write('\n'.join(L)); print('\n'.join(L))
