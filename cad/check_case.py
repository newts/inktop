# -*- coding: utf-8 -*-
"""
check_case.py -- clash check for round 3 (called by build_case.run()).

Every pair of real solids in the closed assembly (base AND lid together), then
the lid swept open about the hinge axis.  Writes out/interference.md and
adds red CLASH_* solids to the open document.
"""
import os
import FreeCAD as App
import Part

MIN_VOL = 0.5
EXPECTED = {   # boards seated on their bosses touch by design
    frozenset(('case_bottom', 'battery_board')),
    frozenset(('ENVELOPE_planned_caps', 'keyboard_syndrome')),
    frozenset(('ENVELOPE_planned_caps', 'detour_extension')),
    # CM4 carrier: the DWG-only boxes overlap the STEP's through-hole legs; the M.2 envelope contains its socket
    frozenset(('cm4_carrier', 'cm4_carrier_dwg')),
    frozenset(('cm4_m2', 'cm4_carrier_dwg')),
    # cable keep-outs start/end at the parts they connect
    frozenset(('KEEPOUT_5v', 'battery_board')), frozenset(('KEEPOUT_5v', 'cm4_carrier_dwg')), frozenset(('KEEPOUT_5v', 'cm4_carrier')),
    frozenset(('KEEPOUT_usb_kb', 'cm4_carrier')), frozenset(('KEEPOUT_usb_kb', 'PLACEHOLDER_kb_daughterboard')),
    frozenset(('KEEPOUT_usb_glider', 'cm4_carrier')), frozenset(('KEEPOUT_usb_kb', 'KEEPOUT_usb_glider')),
}
DROP = (2, 5, 8, 11, 14, 17, 20, 25, 30, 40)   # mm above its seat, along the deck's normal
DECK_SET = ('deck_plate', 'hdmi_adapter', 'hdmi_adapter_holder', 'cm4_carrier', 'cm4_carrier_dwg', 'cm4_module', 'cm4_heatsink', 'cm4_m2',
            'gap_pad', 'hw_cm4_standoffs')      # goes in as one piece
SWEEP = (0, 20, 45, 70, 90, 100, 111, 120, 130, 150)


def check(doc, L):
    import build_case as W
    G = W._gui()
    names = ['case_bottom', 'keyboard_syndrome', 'detour_extension', 'battery_board', 'PLACEHOLDER_raspberry_pi',
             'PLACEHOLDER_kb_daughterboard', 'ENVELOPE_planned_caps', 'deck_plate', 'hw_plate_standoffs', 'case_top', 'lid_bezel', 'eink_panel_ED103TC2', 'modos_mb_r1p3',
             'modos_mega_adapter',
             # host='cm4'
             'cm4_carrier', 'cm4_carrier_dwg', 'cm4_module', 'cm4_heatsink', 'cm4_m2', 'gap_pad', 'hdmi_adapter', 'hdmi_adapter_holder',
             'hw_cm4_standoffs', 'KEEPOUT_5v', 'KEEPOUT_usb_kb', 'KEEPOUT_usb_glider',
             'KEEPOUT_ffc_hdmi', 'KEEPOUT_ffc_usb']
    lidset = {'case_top', 'lid_bezel', 'eink_panel_ED103TC2', 'modos_mb_r1p3', 'modos_mega_adapter'}
    objs = [doc.getObject(n) for n in names if doc.getObject(n)]

    def glob(o):
        s = o.Shape.copy(); s.Placement = o.getGlobalPlacement(); return s

    W.step('clash check: %d parts' % len(objs))
    sh = {o.Name: glob(o) for o in objs}
    # the panel FPC is modelled flat (fold + route are on hold): check the panel without it
    pn = doc.getObject('eink_panel_ED103TC2')
    fpc_local = Part.makeBox(60, 260, 20, App.Vector(-60, -20, -10))      # panel-local x < 0
    def no_fpc(o, pl):
        f = fpc_local.copy(); f.Placement = pl.multiply(f.Placement)
        return f
    if pn:
        sh[pn.Name] = sh[pn.Name].cut(no_fpc(pn, pn.getGlobalPlacement()))
    res, clashes = [], []
    for i in range(len(objs)):
        for j in range(i + 1, len(objs)):
            a, b = objs[i].Name, objs[j].Name
            if frozenset((a, b)) in EXPECTED:
                continue
            sa, sb = sh[a], sh[b]
            if not sa.BoundBox.intersect(sb.BoundBox):
                continue
            try:
                c = sa.common(sb)
            except Exception as e:
                res.append((a, b, -1.0, 'boolean failed: %s' % e)); continue
            if c.Volume > MIN_VOL:
                bb = c.BoundBox
                res.append((a, b, c.Volume, 'x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f' %
                            (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax)))
                clashes.append(('CLASH_%s__%s' % (a, b), c))
        if G:
            G.updateGui()

    ay, az = W.M['hinge_axis'][0] * L['s'], W.M['hinge_axis'][1] * L['s']
    base_parts = {n: sh[n] for n in sh if n not in lidset}
    lid_parts = {n: doc.getObject(n).Shape.copy() for n in sh if n in lidset}
    for n in lid_parts:   # lid-local -> closed global (lid group placement removed)
        lid_parts[n].Placement = doc.getObject(n).Placement
        if n == 'eink_panel_ED103TC2':
            lid_parts[n] = lid_parts[n].cut(no_fpc(pn, doc.getObject(n).Placement))
    sweep = []
    for ang in SWEEP:
        pl = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(1, 0, 0), -ang), App.Vector(0, ay, az))
        for ln, ls in lid_parts.items():
            r = ls.copy(); r.transformShape(pl.toMatrix())
            for bn, bs in base_parts.items():
                if not r.BoundBox.intersect(bs.BoundBox):
                    continue
                v = r.common(bs).Volume
                if v > MIN_VOL:
                    sweep.append((ang, ln, bn, v))
        if G:
            G.updateGui()

    # the deck with everything hung from it, lowered into the base (the cable keep-outs are left out)
    up = L['T'].pl.Rotation.multVec(App.Vector(0, 0, 1))
    drop = []
    for d in DROP:
        for an in DECK_SET:
            if an not in sh:
                continue
            m = sh[an].copy(); m.translate(up * d)
            for bn, bs in base_parts.items():
                if bn in DECK_SET or bn.startswith('KEEPOUT') or not m.BoundBox.intersect(bs.BoundBox):
                    continue
                v = m.common(bs).Volume
                if v > MIN_VOL:
                    drop.append((d, an, bn, v))
        if G:
            G.updateGui()

    for n, c in clashes:
        o = doc.addObject('Part::Feature', n[:60])
        o.Shape = c
        if G:
            o.ViewObject.ShapeColor = (1.0, 0.0, 0.0)
    doc.recompute()
    try:
        doc.saveAs(os.path.join(W.HERE, W.DOC_NAME + '.FCStd'))
    except Exception:
        pass

    lines = ['# Interference, host=%s (closed assembly, real geometry)' % L['P']['host'], '',
             'The panel is checked WITHOUT its FPC tail: the FPC is modelled flat and its fold/route is on hold.', '',
             '| A | B | overlap mm³ | where |', '|---|---|---|---|']
    for a, b, v, w in sorted(res, key=lambda r: -r[2]):
        lines.append('| %s | %s | %.1f | %s |' % (a, b, v, w))
    if not res:
        lines.append('| — | — | — | none |')
    lines += ['', '## Lid opening sweep', '']
    lines += ['- %d°: %s hits %s (%.1f mm³)' % t for t in sweep] or ['- no collisions']
    lines += ['', '## Deck drop-in (with the carrier, adapter and holder on it)', '']
    lines += ['- %d mm up: %s hits %s (%.1f mm³)' % t for t in drop] or ['- no collisions']
    os.makedirs(W.OUT, exist_ok=True)
    open(os.path.join(W.OUT, 'interference.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    W.step('clash check done: %d clashes, %d sweep hits, %d drop-in hits' % (len(res), len(sweep), len(drop)))
    return res, sweep
