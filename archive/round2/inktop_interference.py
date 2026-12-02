"""
inktop_interference.py -- run AFTER inktop_case.FCMacro, with FreeCAD:

    freecadcmd inktop_interference.py

Opens inktop_case.FCStd and intersects the real solids pairwise (case parts vs
boards, boards vs boards).  Writes out/interference.md and adds red
'CLASH_*' solids to a copy of the document (inktop_case_clashes.FCStd) so you
can see each problem in place.
"""
import os
import FreeCAD as App
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
doc = App.openDocument(os.path.join(HERE, 'inktop_case.FCStd'))

GROUPS = {   # only test pairs that can physically meet
    'Bottom': ['case_bottom', 'deck_plate_FR4', 'hw_spacers_nuts', 'PLACEHOLDER_kb_daughterboard',
               'PLACEHOLDER_raspberry_pi', 'keyboard_syndrome', 'battery_board', 'detour_extension'],
    'Lid': ['case_top', 'lid_bezel_FR4', 'eink_panel_ED103TC2', 'modos_mb_r1p3', 'modos_mega_adapter'],
}
EXPECTED = {   # contacts that are intentional (screws, spacers seated on things)
    frozenset(('hw_spacers_nuts', 'deck_plate_FR4')),
}
MIN_VOL = 0.5   # mm^3


def solid_of(o):
    s = o.Shape.copy()
    s.Placement = o.getGlobalPlacement()
    return s


results, clashes = [], []
for g, names in GROUPS.items():
    objs = [doc.getObject(n) for n in names if doc.getObject(n)]
    shapes = {o.Name: solid_of(o) for o in objs}
    for i in range(len(objs)):
        for j in range(i + 1, len(objs)):
            a, b = objs[i].Name, objs[j].Name
            if frozenset((a, b)) in EXPECTED:
                continue
            sa, sb = shapes[a], shapes[b]
            if not sa.BoundBox.intersect(sb.BoundBox):
                continue
            try:
                c = sa.common(sb)
            except Exception as e:
                results.append((a, b, -1, str(e)))
                continue
            if c.Volume > MIN_VOL:
                bb = c.BoundBox
                results.append((a, b, c.Volume, 'x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f' %
                                (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax)))
                clashes.append(('CLASH_%s__%s' % (a, b), c))
    print('checked', g)

# lid sweep: rotate the lid parts about the hinge axis and test against the bottom
import sys
sys.path.insert(0, HERE)
import inktop_layout as IL
Lh = IL.compute()
ay, az = Lh['hinge_axis']
bottom = {n: solid_of(doc.getObject(n)) for n in ('case_bottom', 'detour_extension', 'keyboard_syndrome', 'deck_plate_FR4')
          if doc.getObject(n)}
lidparts = {n: solid_of(doc.getObject(n)) for n in ('case_top', 'lid_bezel_FR4', 'eink_panel_ED103TC2') if doc.getObject(n)}
sweep = []
for ang in (0, 20, 45, 70, 90, 110, 130, 150):
    pl = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(1, 0, 0), -ang), App.Vector(0, ay, az))
    for ln, ls in lidparts.items():
        r = ls.copy(); r.transformShape(pl.toMatrix())
        for bn, bs in bottom.items():
            if not r.BoundBox.intersect(bs.BoundBox):
                continue
            c = r.common(bs)
            if c.Volume > MIN_VOL:
                sweep.append((ang, ln, bn, c.Volume))
print('SWEEP', sweep if sweep else 'no lid/bottom collisions 0..150 deg')

for n, c in clashes:
    o = doc.addObject('Part::Feature', n[:60])
    o.Shape = c
doc.recompute()
doc.saveAs(os.path.join(HERE, 'inktop_case_clashes.FCStd'))

lines = ['# Real-geometry interference (FreeCAD boolean common)', '',
         'Each row is a volume where two solids overlap. Open `inktop_case_clashes.FCStd`; the CLASH_* objects show where.', '',
         '| A | B | overlap mm³ | where |', '|---|---|---|---|']
for a, b, v, w in sorted(results, key=lambda r: -r[2]):
    lines.append('| %s | %s | %.1f | %s |' % (a, b, v, w))
if not results:
    lines.append('| — | — | — | none |')
lines += ['', '## Lid opening sweep (0-150 deg about the hinge axis)', '']
lines += ['- %d deg: %s hits %s (%.1f mm3)' % t for t in sweep] or ['- no collisions']
open(os.path.join(HERE, 'out', 'interference.md'), 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
