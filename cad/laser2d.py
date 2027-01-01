# -*- coding: utf-8 -*-
"""laser2d.py -- the one place that writes laser files. Every DXF says it is in mm, 1:1 (plain Python, no FreeCAD)."""
import math
import re


def write_dxf(path, ents):
    """ents: DXF entities as text (LINE, CIRCLE, ARC), coordinates in mm from the origin"""
    ents = ''.join(ents)
    xs, ys = [0.0], [0.0]
    for e in re.split(r'(?m)^0\n(?=[A-Z])', ents):
        t = e.split('\n')
        g = dict(zip(t[1::2], t[2::2]))       # t[0] is the entity's name
        if t[0] == 'LINE':
            xs += [float(g['10']), float(g['11'])]; ys += [float(g['20']), float(g['21'])]
        elif t[0] == 'CIRCLE':
            r = float(g['40'])
            xs += [float(g['10']) - r, float(g['10']) + r]; ys += [float(g['20']) - r, float(g['20']) + r]
        elif t[0] == 'ARC':
            r, a0, a1 = float(g['40']), float(g['50']), float(g['51'])
            a1 += 360 * (a1 <= a0)
            for a in [a0, a1] + [90 * k for k in range(9) if a0 < 90 * k < a1]:
                xs.append(float(g['10']) + r * math.cos(math.radians(a))); ys.append(float(g['20']) + r * math.sin(math.radians(a)))
    w, h = max(xs), max(ys)
    head = ('999\nUnits: millimetres, scale 1:1, overall size %.2f x %.2f mm\n' % (w, h) +
            '0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n'
            '9\n$INSUNITS\n70\n4\n'            # 4 = mm
            '9\n$MEASUREMENT\n70\n1\n'         # 1 = metric
            '9\n$EXTMIN\n10\n%.4f\n20\n%.4f\n30\n0\n9\n$EXTMAX\n10\n%.4f\n20\n%.4f\n30\n0\n0\nENDSEC\n' % (min(xs), min(ys), w, h))
    with open(path, 'w', encoding='utf-8') as f:
        f.write(head + '0\nSECTION\n2\nENTITIES\n' + ents + '0\nENDSEC\n0\nEOF\n')


def write_svg(path, pts, margin=1.0):
    """one closed outline, or a list of them (y up, mm), as an SVG in real mm, with an empty margin around it"""
    lines = pts if isinstance(pts[0], list) else [pts]; pts = [p for l in lines for p in l]
    x0, y1 = min(p[0] for p in pts), max(p[1] for p in pts)
    w, h = max(p[0] for p in pts) - x0, y1 - min(p[1] for p in pts)
    d = ' '.join('M ' + ' L '.join('%.4f %.4f' % (x - x0 + margin, y1 - y + margin) for x, y in l) + ' Z' for l in lines)
    W, H = w + 2 * margin, h + 2 * margin
    with open(path, 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="%.4fmm" height="%.4fmm" viewBox="0 0 %.4f %.4f">\n'
                '<desc>Units: millimetres, scale 1:1. The outline is %.2f x %.2f mm.</desc>\n'
                '<path d="%s" fill="none" stroke="#000000" stroke-width="0.1"/>\n</svg>\n' % (W, H, W, H, w, h, d))
