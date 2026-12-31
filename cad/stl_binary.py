# -*- coding: utf-8 -*-
"""
stl_binary.py -- STLs as binary: the same triangles as FreeCAD's text STLs, about a fifth of the size (plain Python).
GitHub warns above 50 MB, and the two case halves were over that as text.
"""
import os
import struct


def to_binary(path):
    """Rewrites a text STL as binary, in place. STL has no units: the header says mm."""
    tris, rec = [], []
    with open(path, encoding='ascii') as f:
        for line in f:
            w = line.split()
            if not w:
                continue
            if w[0] == 'facet':
                rec = [float(x) for x in w[2:5]]
            elif w[0] == 'vertex':
                rec += [float(x) for x in w[1:4]]
            elif w[0] == 'endfacet':
                if len(rec) != 12:
                    raise ValueError('%s: a facet without three corners' % path)
                tris.append(struct.pack('<12fH', *rec, 0))
    if not tris:
        raise ValueError('%s: no triangles, or not a text STL' % path)
    tmp = path + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(b'Inktop, binary STL, units mm'.ljust(80, b' ') + struct.pack('<I', len(tris)) + b''.join(tris))
    os.replace(tmp, path)


def write_stl(shape, path):
    """Part.Shape -> binary STL (exportStl itself writes text)"""
    shape.exportStl(path)
    to_binary(path)
