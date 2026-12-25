# -*- coding: utf-8 -*-
"""
make_fab.py -- files for the printer and the laser, from the last build (plain Python, no FreeCAD).

    python3 cad/make_fab.py        # after build_case.run(), which writes the STLs this reads

out/bambu_fit_tests.3mf          the small parts to print now, laid out on one plate; slice in Bambu Studio
out/lightpipe_slot_coupon.dxf    the deck's light pipe slot in a small plate: try the snap in scrap of the deck's sheet
"""
import ast
import os
import re
import struct
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
PLATE = [('lightpipe_holder', 2), ('adapter_platform_testfit', 1), ('flange_testfit', 1)]      # part, copies
FLIP = {'flange_testfit'}                                    # turned over: deck face on the bed, flange up, no supports
GAP, CENTRE = 10.0, 128.0                                    # between parts; middle of a 256 mm bed


def read_stl(path):
    """-> (vertices, triangles), shared corners merged, sitting at the origin"""
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[80:84])[0] if len(b) > 84 else 0
    if len(b) == 84 + 50 * n:
        pts = [struct.unpack('<3f', b[84 + 50 * i + 12 + 12 * k:84 + 50 * i + 24 + 12 * k]) for i in range(n) for k in range(3)]
    else:
        pts = [tuple(map(float, m)) for m in re.findall(r'vertex\s+(\S+)\s+(\S+)\s+(\S+)', b.decode('ascii'))]
    lo = [min(p[i] for p in pts) for i in range(3)]
    idx, tri = {}, []
    for i in range(0, len(pts), 3):
        t = [idx.setdefault(tuple(round(c - l, 4) for c, l in zip(p, lo)), len(idx)) for p in pts[i:i + 3]]
        if len(set(t)) == 3:
            tri.append(t)
    return list(idx), tri


def write_3mf(path, plate):
    objs, items, x = [], [], 0.0
    for oid, (name, copies) in enumerate(plate, 1):
        vs, ts = read_stl(os.path.join(OUT, name + '.stl'))
        if name in FLIP:                                     # half a turn about y, not a mirror
            w, h = max(v[0] for v in vs), max(v[2] for v in vs)
            vs = [(w - v[0], v[1], h - v[2]) for v in vs]
        w, d = max(v[0] for v in vs), max(v[1] for v in vs)
        objs.append('<object id="%d" name="%s" type="model"><mesh><vertices>%s</vertices><triangles>%s</triangles></mesh></object>' % (
            oid, name, ''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>' % v for v in vs),
            ''.join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(t) for t in ts)))
        for _ in range(copies):
            items.append((oid, x, -d / 2)); x += w + GAP
    x0 = CENTRE - (x - GAP) / 2
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>%s</resources><build>%s</build></model>' % (
                 ''.join(objs), ''.join('<item objectid="%d" transform="1 0 0 0 1 0 0 0 1 %.3f %.3f 0"/>' % (o, x0 + a, CENTRE + b) for o, a, b in items)))
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for n, s in (('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                      '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'),
                     ('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                      '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'),
                     ('3D/3dmodel.model', model)):
            z.writestr(zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)), s, zipfile.ZIP_DEFLATED)      # fixed date: same input, same file


def write_coupon(path, w=45.0, h=25.0):
    src = open(os.path.join(HERE, 'build_case.py'), encoding='utf-8').read()
    ln, wd, r = ast.literal_eval(re.search(r'lp_slot=(\([^)]*\))', src).group(1))
    e = []

    def line(a, b):
        e.append('0\nLINE\n8\n0\n10\n%.4f\n20\n%.4f\n30\n0\n11\n%.4f\n21\n%.4f\n31\n0\n' % (a + b))
    c = [(0.0, 0.0), (w, 0.0), (w, h), (0.0, h)]
    for a, b in zip(c, c[1:] + c[:1]):
        line(a, b)
    x0, x1, y0, y1 = (w - ln) / 2, (w + ln) / 2, (h - wd) / 2, (h + wd) / 2
    line((x0 + r, y0), (x1 - r, y0)); line((x1, y0 + r), (x1, y1 - r)); line((x1 - r, y1), (x0 + r, y1)); line((x0, y1 - r), (x0, y0 + r))
    for cx, cy, a in ((x1 - r, y0 + r, 270), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        e.append('0\nARC\n8\n0\n10\n%.4f\n20\n%.4f\n30\n0\n40\n%.4f\n50\n%d\n51\n%d\n' % (cx, cy, r, a, (a + 90) % 360))
    open(path, 'w', encoding='utf-8').write('0\nSECTION\n2\nENTITIES\n' + ''.join(e) + '0\nENDSEC\n0\nEOF\n')


if __name__ == '__main__':
    write_3mf(os.path.join(OUT, 'bambu_fit_tests.3mf'), PLATE)
    write_coupon(os.path.join(OUT, 'lightpipe_slot_coupon.dxf'))
    print('wrote bambu_fit_tests.3mf and lightpipe_slot_coupon.dxf')
