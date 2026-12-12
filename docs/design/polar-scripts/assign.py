"""Place the 7 thematic triads on the 7 geometric triads of the frame.
Rule: T1 (default view) on x, y, z. Then minimise sum over line pairs in different triads of
s_kl * cos^2(angle), where s_kl = shared questionnaire share of lines k and l
(sum over questionnaires of min(share_k, share_l)). Lines drawing on the same questionnaire
are kept apart, so one questionnaire's answering style does not make two spikes look alike."""
import json, itertools
import numpy as np
from collections import Counter
from fmap import M, LINES

rng = np.random.default_rng(3)
U = np.load('frame_U.npy')  # 21 x 3; rows 3g..3g+2 = geometric triad g
names = [l[0] for l in LINES]
tri = {}
for l in LINES: tri.setdefault(l[1], []).append(l[0])
T = sorted(tri)  # T1..T7

def src(k):
    ex, i = k
    return ex if ex != 'borderline_pas' else 'bp:' + i.split('.')[0]
share = {}
for n in names:
    c = Counter(src(k) for k, v in M.items() if v[0] == n)
    tot = sum(c.values()); share[n] = {e: c[e] / tot for e in c}
S = np.zeros((21, 21))
for a, na in enumerate(names):
    for b, nb in enumerate(names):
        if a != b:
            S[a, b] = sum(min(share[na].get(e, 0), share[nb].get(e, 0)) for e in share[na])

def layout(perm_t, perm_in):
    # perm_t[g] = index into T of the thematic triad on geometric triad g; perm_in[g] = permutation
    D = {}
    for g in range(7):
        lines3 = tri[T[perm_t[g]]]
        for j in range(3):
            D[lines3[perm_in[g][j]]] = U[3 * g + j]
    return D

def cost(D):
    V = np.array([D[n] for n in names])
    C = (V @ V.T) ** 2
    same = np.array([[LINES[a][1] == LINES[b][1] for b in range(21)] for a in range(21)])
    return float((S * C * (~same)).sum() / 2)

perms = list(itertools.permutations(range(3)))
best = None
for restart in range(200):
    pt = [0] + list(rng.permutation(range(1, 7)))
    pi = [(0, 1, 2)] + [perms[rng.integers(6)] for _ in range(6)]
    c = cost(layout(pt, pi))
    improved = True
    while improved:
        improved = False
        for g in range(1, 7):
            for p in perms:
                pi2 = list(pi); pi2[g] = p
                c2 = cost(layout(pt, pi2))
                if c2 < c - 1e-12: pi, c, improved = pi2, c2, True
        for g1 in range(1, 7):
            for g2 in range(g1 + 1, 7):
                pt2 = list(pt); pt2[g1], pt2[g2] = pt2[g2], pt2[g1]
                pi2 = list(pi); pi2[g1], pi2[g2] = pi2[g2], pi2[g1]
                c2 = cost(layout(pt2, pi2))
                if c2 < c - 1e-12: pt, pi, c, improved = pt2, pi2, c2, True
    if best is None or c < best[0]: best = (c, pt, pi)
c, pt, pi = best
D = layout(pt, pi)
# a random layout for comparison
rc = [cost(layout([0] + list(rng.permutation(range(1, 7))), [(0, 1, 2)] + [perms[rng.integers(6)] for _ in range(6)])) for _ in range(500)]
print('best cost %.3f; random layouts: mean %.3f, min %.3f' % (c, np.mean(rc), np.min(rc)))
V = np.array([D[n] for n in names])
G = V @ V.T
ang = np.degrees(np.arccos(np.clip(np.abs(G), 0, 1)))
np.fill_diagonal(ang, 999)
print('min angle %.2f mean nearest %.2f' % (ang.min(), ang.min(1).mean()))
nb = {}
for a, n in enumerate(names):
    order = np.argsort(ang[a])
    nb[n] = [(names[b], round(float(ang[a, b]), 1), 'same sign' if G[a, b] > 0 else 'opposite sign') for b in order[:4]]
    print(n, [x[:2] for x in nb[n]])
# shared-questionnaire pairs and their angles
pairs = sorted(((S[a, b], names[a], names[b], ang[a, b]) for a in range(21) for b in range(a + 1, 21) if LINES[a][1] != LINES[b][1]), reverse=True)[:12]
print('most questionnaire-sharing pairs (share, angle):')
for p in pairs: print('  %s-%s share %.2f angle %.1f' % (p[1], p[2], p[0], p[3]))
# max |x| in sphere mode, x = (1/7) sum p_k u_k
best_r = 0
for _ in range(20000):
    v = rng.normal(size=3); v /= np.linalg.norm(v)
    r = np.abs(V @ v).sum() / 7
    best_r = max(best_r, r)
print('max |x| about %.3f' % best_r)
json.dump({n: [round(float(x), 6) for x in D[n]] for n in names}, open('dirs.json', 'w'), indent=1)
json.dump(nb, open('neighbours.json', 'w'), indent=1)
print('tight:', np.round(V.T @ V, 9))
