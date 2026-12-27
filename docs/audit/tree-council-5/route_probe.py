import sys,json,copy,glob
sys.path.insert(0,'modules')
from descent import gather as G
t=G.load_tree()
P={p['n']:p for p in t['paths']}
from collections import Counter
R=t['ruling']['routes']
def walk(s,r):
    at='keter' if s=='daat' else s; out=[at]
    for n in list(r)+[10]:
        a,b=P[n]['joins']; at=b if a==at else a; out.append(at)
    return out
for s,r in R.items():
    if isinstance(r,list): print(s,r,walk(s,r))
used=sorted({n for r in R.values() if isinstance(r,list) for n in r}|{10,11,12}); print('carry',used,len(used))
order=['keter','chokhmah','binah','chesed','gevurah','tiferet','netzach','hod','yesod','malkhut']
flash=[next(n for n,p in P.items() if set(p['joins'])=={a,b}) for a,b in zip(order,order[1:])]
print('flash',flash,'carrying',[n for n in flash if n in used])
src=[f for f in glob.glob('modules/visualizer/samples/*full*.json')+glob.glob('modules/descent/tests/fixtures/*.json')]
print(src)
snap=json.load(open([f for f in src if 'full' in f][0]))
g=G.descend(copy.deepcopy(snap),tree=t)
t2=copy.deepcopy(t)
t2['ruling']['routes'].update({'chokhmah':[5,7,21],'binah':[6,8,22],'chesed':[7,21],'gevurah':[8,22]})
g2=G.descend(copy.deepcopy(snap),tree=t2)
print('as built',len(g.keys),Counter(k.namespace for k in g.keys.values()))
print('data-only edit',len(g2.keys),Counter(k.namespace for k in g2.keys.values()))
print('polar as built', {k:v.value.get('missing_sphere') for k,v in g.keys.items() if k.startswith('polar.')})
print('polar after', {k:v.value.get('missing_sphere') for k,v in g2.keys.items() if k.startswith('polar.')})
# same tree with the relay set and LOWER widened
G.LOWER=('netzach','hod','yesod','chokhmah','binah','chesed','gevurah')
g3=G.descend(copy.deepcopy(snap),tree=t2)
print('code widened',len(g3.keys),'values equal', {k:v.value for k,v in g3.keys.items()}=={k:v.value for k,v in g.keys.items()}, 'routes changed',sum(g3.keys[k].route!=g.keys[k].route for k in g.keys))
raw=G.as_of_view(snap); same=bad=0
G.LOWER=('netzach','hod','yesod')
for m,b in raw['blocks'].items():
    for k,v in b['values'].items():
        if k in g.keys: same+=g.keys[k].value==v; bad+=g.keys[k].value!=v
print('opened values unchanged by the descent',same,'changed',bad)
