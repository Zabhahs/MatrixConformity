import itertools, json
from collections import defaultdict, Counter
from fmap import M, LEFT, LINES, ROWS, sphere, IDEAL

byid = {(r['exam'], r['id']): r for r in ROWS}
BOTH = ('pasq_ab', 'aacs11', 'polarity7', 'presentation7')
combos = list(itertools.product('EI', 'RF', 'AU'))

def shown(k, poles):
    ex, i = k
    if ex != 'pasqb': return True
    return i[0] in poles

out = {}
for ln, tri, a, b, mean in LINES:
    items = [k for k, v in M.items() if v[0] == ln]
    fmts = Counter(byid[k]['response_format'] for k in items)
    exams = Counter(k[0] if k[0] != 'borderline_pas' else 'bp:' + k[1].split('.')[0] for k in items)
    sph = sorted({sphere(*k) for k in items})
    own_neg = [k for k in items if byid[k]['response_format'] not in BOTH and M[k][1] < 0]
    own_pos = [k for k in items if byid[k]['response_format'] not in BOTH and M[k][1] > 0]
    both = [k for k in items if byid[k]['response_format'] in BOTH]
    per = [sum(1 for k in items if shown(k, c)) for c in combos]
    perneg = [sum(1 for k in own_neg if shown(k, c)) for c in combos]
    perboth = [sum(1 for k in both if shown(k, c)) for c in combos]
    out[ln] = dict(n=len(items), per=(min(per), max(per)), own_neg=len(own_neg), own_pos=len(own_pos),
                   both=len(both), both_per=(min(perboth), max(perboth)), fmts=dict(fmts), exams=dict(exams), spheres=sph)
    print(f"{ln:7s} defs={len(items):3d} per={min(per)}-{max(per)} own-1={len(own_neg)} own+1={len(own_pos)} both={len(both)}({min(perboth)}-{max(perboth)}) spheres={sph}")
    print('        ', dict(exams))
tot = sum(v['n'] for v in out.values())
print('total', tot)
# per person total
per_total = [sum(1 for k in M if shown(k, c)) for c in combos]
print('per person placed', min(per_total), max(per_total))
json.dump(out, open('fstats.json', 'w'), indent=1)
