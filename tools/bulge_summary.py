"""Combine bulge game results into one markdown report. usage: python tools/bulge_summary.py DIR OUT.md"""
import glob, json, os, sys
from collections import Counter
d, out = sys.argv[1], sys.argv[2]
runs = sorted((json.load(open(f)) for f in glob.glob(os.path.join(d, '**', 'game-*.json'), recursive=True)), key=lambda r: (r['us'], r['seed']))
H0 = 0
def day(n): return 'never' if n is None else ['16','17','18','19','20','21','22','23','24','25','26','27','28','29','30','31'][n] + ' Dec' if n < 16 else f'{n-15} Jan'
L = [f'# Battle of the Bulge test batch', '', f'{len(runs)} games. Version {os.environ.get("BT_VERSION","")}.', '']
for mode in sorted({r['us'] for r in runs}):
    rs = [r for r in runs if r['us'] == mode]
    L += [f'## American side: {mode}', '', '| Seed | Result | Ahead | Even | Behind | Closest to Meuse (hexes) | St. Vith fell | Houffalize fell | Bastogne | German thrusts |', '|---|---|---|---|---|---|---|---|---|---|']
    for r in rs:
        c = r['card']; hb = r['hb'] or {}; f = hb.get('fell', {})
        up = sum(x['r'] == 1 for x in c); dn = sum(x['r'] == -1 for x in c)
        bast = 'taken ' + day(f['Bastogne']) if 'Bastogne' in f else ('cut off, held' if hb.get('cut') else 'never cut off')
        L.append(f"| {r['seed']} | {(r['over'] or {}).get('level','unfinished')} | {up} | {len(c)-up-dn} | {dn} | {hb.get('minD')} | {day(f.get('St. Vith'))} | {day(f.get('Houffalize'))} | {bast} | {'; '.join(r['thrusts'][:3])} |")
    res = Counter((r['over'] or {}).get('level', 'unfinished') for r in rs)
    L += ['', 'Results: ' + ', '.join(f'{k} {v}' for k, v in res.most_common()), '']
    names = [x['lbl'] for x in rs[0]['card']] if rs else []
    L += ['| Benchmark | Ahead | Even | Behind |', '|---|---|---|---|']
    for i, n in enumerate(names):
        rr = [r['card'][i]['r'] for r in rs]
        L.append(f'| {n} | {rr.count(1)} | {rr.count(0)} | {rr.count(-1)} |')
    errs = [(r['seed'], e) for r in rs for e in r['errors']]
    L += ['', f'Script errors: {len(errs)}'] + [f'- seed {s}: {e}' for s, e in errs[:10]] + ['']
open(out, 'w').write('\n'.join(L)); print('\n'.join(L))
