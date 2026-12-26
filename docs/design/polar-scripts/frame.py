"""Seven right-angled triads (21 lines) spread so the smallest angle between any two lines is
as large as found. Triad 0 is the identity (x, y, z). Any union of orthonormal triads is a tight
frame: sum u u^T = 7 I exactly."""
import numpy as np
rng = np.random.default_rng(11)

def qrot(q):
    q = q / np.linalg.norm(q)
    w, x, y, z = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])

def lines(Q):
    U = [np.eye(3)] + [qrot(q).T for q in Q]   # rows = unit vectors of each triad
    return np.vstack(U)

def minang(U):
    G = np.abs(U @ U.T); np.fill_diagonal(G, 0)
    return np.degrees(np.arccos(min(1, G.max())))

def soft(Q, beta):
    U = lines(Q)
    G = np.abs(U @ U.T); np.fill_diagonal(G, 0)
    return np.log(np.exp(beta * G).sum()) / beta

best = None
for trial in range(60):
    Q = rng.normal(size=(6, 4))
    step = 0.3
    f = soft(Q, 30)
    for it in range(6000):
        beta = 30 + it * 0.05
        Qn = Q + rng.normal(size=Q.shape) * step
        fn = soft(Qn, beta)
        if fn < soft(Q, beta):
            Q = Qn
        if it % 1000 == 999: step *= 0.5
    U = lines(Q)
    m = minang(U)
    if best is None or m > best[0]:
        best = (m, U.copy()); print('trial', trial, 'min angle %.2f' % m, flush=True)
m, U = best
np.save('frame_U.npy', U)
print('final min angle %.2f' % m)
S = U.T @ U
print('sum u u^T =\n', np.round(S, 10))
