# -*- coding: utf-8 -*-
"""
check_mesh.py -- second opinion on check_case.py: the same jobs, without FreeCAD's booleans (they can fail silently).

Each part is meshed and cut into vertical lines on a fine grid; two parts overlap where both are solid on the same line.
Overlaps thinner than the grid step sideways can slip through; heights are exact to the mesh (0.05 mm).
Used by check_parallel.py.
"""
import math

import numpy as np

STEP = 0.4
X0, Y0, NX, NY = -60.0 + 0.0137, -330.0 + 0.0291, 1100, 1100      # x -60..380, y -330..110


def mesh(shape):
    tris = []
    for s in (shape.Solids or [shape]):
        vs, fs = s.tessellate(0.05)
        a = np.array([(p.x, p.y, p.z) for p in vs])[np.array(fs)]
        vol = np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])).sum()
        tris.append(a if vol > 0 else a[:, ::-1])
    return np.concatenate(tris)


def lines(t, clip=False):
    """mesh -> (column, z, +1 going into the solid / -1 coming out), sorted.
    clip: the part may reach outside the grid (the opened lid); what's out there can't meet a part that lies inside it"""
    a, b, c = t[:, 0, :], t[:, 1, :], t[:, 2, :]
    d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    lo, hi = t.min(1), t.max(1)
    i0 = np.ceil((lo[:, 0] - X0) / STEP).astype(int); i1 = np.ceil((hi[:, 0] - X0) / STEP).astype(int)
    j0 = np.ceil((lo[:, 1] - Y0) / STEP).astype(int); j1 = np.ceil((hi[:, 1] - Y0) / STEP).astype(int)
    if clip:
        i0, i1, j0, j1 = np.maximum(i0, 0), np.minimum(i1, NX), np.maximum(j0, 0), np.minimum(j1, NY)
    elif i0.min() < 0 or j0.min() < 0 or i1.max() > NX or j1.max() > NY:
        raise ValueError('part outside the grid')
    col, zz, sg = [], [], []
    for k in np.nonzero((i1 > i0) & (j1 > j0) & (np.abs(d) > 1e-12))[0]:
        gi, gj = np.meshgrid(np.arange(i0[k], i1[k]), np.arange(j0[k], j1[k]))
        x = X0 + gi * STEP - a[k, 0]; y = Y0 + gj * STEP - a[k, 1]
        l1 = (x * (c[k, 1] - a[k, 1]) - y * (c[k, 0] - a[k, 0])) / d[k]
        l2 = ((b[k, 0] - a[k, 0]) * y - (b[k, 1] - a[k, 1]) * x) / d[k]
        m = (l1 >= 0) & (l2 >= 0) & (l1 + l2 < 1)
        if m.any():
            col.append((gi * NY + gj)[m]); zz.append((a[k, 2] + l1 * (b[k, 2] - a[k, 2]) + l2 * (c[k, 2] - a[k, 2]))[m])
            sg.append(np.full(m.sum(), -1 if d[k] > 0 else 1))
    if not col:
        return np.zeros(0, int), np.zeros(0), np.zeros(0, int), 0
    col, zz, sg = np.concatenate(col), np.concatenate(zz), np.concatenate(sg)
    bad = np.bincount(col, weights=sg, minlength=NX * NY) != 0        # a line exactly through an edge: leave it out
    ok = ~bad[col]
    col, zz, sg = col[ok], zz[ok], sg[ok]
    o = np.lexsort((zz, col))
    return col[o], zz[o], sg[o], int(bad.sum())


def volume(p):
    return -(p[1] * p[2]).sum() * STEP * STEP if len(p[0]) else 0.0


def overlap(p, q):
    """-> (volume, where)"""
    if not len(p[0]) or not len(q[0]):
        return 0.0, ''
    col = np.concatenate([p[0], q[0]]); z = np.concatenate([p[1], q[1]])
    a = np.concatenate([p[2], np.zeros(len(q[2]), int)]); b = np.concatenate([np.zeros(len(p[2]), int), q[2]])
    o = np.lexsort((z, col)); col, z = col[o], z[o]
    n = (col[1:] == col[:-1]) & (np.cumsum(a[o])[:-1] > 0) & (np.cumsum(b[o])[:-1] > 0) & (z[1:] > z[:-1])
    if not n.any():
        return 0.0, ''
    z0, z1, k = z[:-1][n], z[1:][n], col[:-1][n]
    x, y = X0 + k // NY * STEP, Y0 + k % NY * STEP
    return float((z1 - z0).sum()) * STEP * STEP, 'x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f' % (x.min(), x.max(), y.min(), y.max(), z0.min(), z1.max())


SIDE = np.array([250.0, -150.0, 0.0])     # shifts the part into the grid when the lines run along x instead of z


class Mesher:
    """runs check_case.py's jobs on meshes, keeping the parts that don't move.  Lines along z; if a part's mesh has gaps
    (lines left out), also along x, so that nothing hides behind them"""
    def __init__(self, parts):
        self.p, self.tri, self.cut, self.last = parts, {}, {}, None

    def tris(self, n, lid=False):
        if (n, lid) not in self.tri:
            self.tri[n, lid] = mesh(self.p.lid[n] if lid else self.p.sh[n])
        return self.tri[n, lid]

    def lines(self, key, tri, side, clip):
        if (key, side) not in self.cut:
            t = tri()
            self.cut[key, side] = lines(t[:, :, [1, 2, 0]] + SIDE if side else t, clip)
        return self.cut[key, side]

    def moved(self, job):
        if job[0] == 'drop':
            return self.tris(job[3]) + np.array(self.p.up) * job[2]
        a = math.radians(-job[1]); c, s = math.cos(a), math.sin(a)      # the lid turned by -angle about the hinge axis
        h = np.array([0, self.p.ay, self.p.az])
        return (self.tris(job[2], True) - h) @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]]).T + h

    def run(self, job):
        key = job[:-1]
        if job[0] == 'pair':
            A = lambda side: self.lines(job[1], lambda: self.tris(job[1]), side, False)
        else:
            if self.last not in (None, key):
                self.cut.pop((self.last, 0), None); self.cut.pop((self.last, 1), None)
            self.last = key
            A = lambda side: self.lines(key, lambda: self.moved(job), side, True)
        B = lambda side: self.lines(job[-1], lambda: self.tris(job[-1]), side, False)
        p, q = A(0), B(0)
        best = overlap(p, q)
        if p[3] or q[3]:
            v, w = overlap(A(1), B(1))
            if v > best[0]:
                best = (v, '(seen along x; here x is y + 250, y is z - 150, z is x) ' + w)
        return best
