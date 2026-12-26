import json, math
import numpy as np

def conf(ys, ws, shown):
    W = sum(ws); P = sum(w * y for w, y in zip(ws, ys)) / W
    var = sum(w * (y - P) ** 2 for w, y in zip(ws, ys)) / W
    neff = W * W / sum(w * w for w in ws)
    h = 1.96 * math.sqrt(var) / math.sqrt(neff)
    kappa = len(ys) / shown
    return P, math.sqrt(var), neff, h, kappa, kappa * max(0, 1 - h)

# ---- OPEN, F-pole person (8 items shown)
rows = [
 ('pasq.17', 'pasq_ab', 'b', -1, +1),
 ('pasq.44', 'pasq_ab', 'a', +1, +1),
 ('type_modes.IF_2', 'freq5', 5, (5 - 3) / 2, -1),
 ('type_modes.EF_3', 'freq5', 4, (4 - 3) / 2, +1),
 ('raadsr.43', 'raadsr4', 'only_now', 1 / 3, +1),
 ('pasqb.F21', 'pasq_ab', 'b', -1, +1),
 ('pasqb.F22', 'pasq_ab', 'b', -1, +1),
 ('pasqb.F28', 'pasq_ab', 'b', -1, +1),
]
cs = [y * d for _, _, _, y, d in rows]
for r, c in zip(rows, cs): print(r, round(c, 3))
P, sd, neff, h, k, c = conf(cs, [1] * len(cs), 8)
print('OPEN sum %.3f P %.3f sd %.3f neff %.1f h %.3f kappa %.2f conf %.3f' % (sum(cs), P, sd, neff, h, k, c))

# ---- DRAW ideal point
anima = {1: [2, 2, 1], 2: [4, 3, 4], 3: [4, 4, 3], 4: [2, 3, 2]}
animus = {s: [1, 1, 1] for s in (1, 2, 3, 4)}
loc = {1: -1, 2: -1 / 3, 3: 1 / 3, 4: 1}
es, ls = [], []
for bank in (anima, animus):
    for s, xs in bank.items():
        for x in xs:
            es.append((x - 1) / 4); ls.append(loc[s])
W = sum(es); Pd = sum(e * l for e, l in zip(es, ls)) / W
var = sum(e * (l - Pd) ** 2 for e, l in zip(es, ls)) / W
neff = W * W / sum(e * e for e in es)
hd = 1.96 * math.sqrt(var) / math.sqrt(neff)
print('DRAW sum e %.2f, sum e*loc %.3f, P %.3f, sd %.3f, neff %.2f, h %.3f' % (W, sum(e * l for e, l in zip(es, ls)), Pd, math.sqrt(var), neff, hd))
# signed-agreement reading (old) for comparison
ys = []
for bank in (anima, animus):
    for s, xs in bank.items():
        for x in xs:
            ys.append(((x - 3) / 2, loc[s]))
old = sum(y * l for y, l in ys) / sum(abs(l) for _, l in ys)
print('DRAW under signed agreement would be %.3f' % old)

# ---- sphere example
D = json.load(open('dirs.json'))
names = list(D)
p = {'PEOPLE': 0.40, 'EASE': 0.10, 'OPEN': -0.40, 'READ': 0.55, 'FEEL': 0.35, 'BONDS': -0.30,
     'MF': 0.20, 'FITS': 0.25, 'MANNER': -0.50, 'SELF': -0.20, 'MOOD': -0.10, 'STRESS': -0.19,
     'MIND': 0.45, 'HEART': -0.15, 'FOCUS': 0.05, 'CHANGE': 0.15, 'CARE': -0.35, 'SENSES': -0.25,
     'SEX': -0.36, 'DRAW': 0.09, 'FACE': -0.30}
U = np.array([D[n] for n in names]); pv = np.array([p[n] for n in names])
x = np.linalg.solve(U.T @ U, U.T @ pv)
fit = 1 - ((pv - U @ x) ** 2).sum() / (pv ** 2).sum()
r = np.linalg.norm(U.T @ pv) / np.abs(pv).sum()
print('sphere x', np.round(x, 3), '|x| %.3f fit %.3f r %.3f' % (np.linalg.norm(x), fit, r))
print('x equals mean of triads:', np.allclose(x, U.T @ pv / 7))
# with SEX, DRAW, FACE missing (not yet answered)
keep = [i for i, n in enumerate(names) if n not in ('SEX', 'DRAW', 'FACE')]
U2, p2 = U[keep], pv[keep]
x2 = np.linalg.solve(U2.T @ U2, U2.T @ p2)
fit2 = 1 - ((p2 - U2 @ x2) ** 2).sum() / (p2 ** 2).sum()
print('missing T7: x', np.round(x2, 3), 'fit %.3f' % fit2)
print('T1 triad view:', p['PEOPLE'], p['EASE'], p['OPEN'])
json.dump({'p': p, 'x': list(np.round(x, 4)), 'fit': round(float(fit), 4), 'r': round(float(r), 4),
           'x_missing_T7': list(np.round(x2, 4)), 'fit_missing_T7': round(float(fit2), 4)}, open('sphere_example.json', 'w'))
