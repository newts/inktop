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
    frozenset(('KEEPOUT_usb_kb', 'cm4_carrier')),
    frozenset(('KEEPOUT_usb_glider', 'cm4_carrier')), frozenset(('KEEPOUT_usb_kb', 'KEEPOUT_usb_glider')),
}
DROP = (2, 5, 8, 11, 14, 17, 20, 25, 30, 40)   # mm above its seat, along the deck's normal
CARRIER_SET = ('cm4_carrier', 'cm4_carrier_dwg', 'cm4_module', 'cm4_heatsink', 'cm4_m2', 'gap_pad')
DECK_SET = ('deck_plate', 'lightpipe_holder', 'lightpipe_comb', 'power_holder', 'power_button', 'power_led_pipe')      # the light pipes hang in the deck
# lowered in one after the other: (what, parts that move, parts that are not in yet)
DROP_STEPS = (('carrier', CARRIER_SET, DECK_SET), ('deck', DECK_SET, ()))
SWEEP = (0, 20, 45, 70, 90, 100, 111, 120, 130, 150)


NAMES = ['case_bottom', 'keyboard_syndrome', 'detour_extension', 'battery_board', 'PLACEHOLDER_raspberry_pi',
         'ENVELOPE_planned_caps', 'deck_plate', 'lightpipe_holder', 'lightpipe_comb', 'power_holder', 'power_button', 'power_led_pipe', 'power_switch', 'back_panel', 'hw_plate_standoffs', 'case_top', 'lid_bezel', 'eink_panel_ED103TC2', 'modos_mb_r1p3',
         'modos_mega_adapter',
         # host='cm4'
         'cm4_carrier', 'cm4_carrier_dwg', 'cm4_module', 'cm4_heatsink', 'cm4_m2', 'gap_pad', 'hdmi_adapter',
         'KEEPOUT_5v', 'KEEPOUT_usb_kb', 'KEEPOUT_usb_glider', 'KEEPOUT_ffc_hdmi', 'KEEPOUT_ffc_usb']
LIDSET = {'case_top', 'lid_bezel', 'eink_panel_ED103TC2', 'modos_mb_r1p3', 'modos_mega_adapter'}
V = App.Vector


class Parts:
    """the shapes to test: sh = closed assembly (global), lid = the lid parts in the lid's own frame"""
    def __init__(self, doc, L):
        import build_case as W
        self.sh, self.lid = {}, {}
        new = [o.Name for o in doc.Objects if o.isDerivedFrom('Part::Feature') and o.Name not in NAMES and not o.Name.startswith('CLASH_')]
        if new:
            raise RuntimeError('parts missing from check_case.NAMES, they would not be checked: ' + ', '.join(new))
        fpc = Part.makeBox(60, 260, 20, V(-60, -20, -10))      # panel-local x < 0: the FPC is modelled flat (fold on hold), left out
        for n in NAMES:
            o = doc.getObject(n)
            if not o:
                continue
            for out, pl in ((self.sh, o.getGlobalPlacement()), (self.lid, o.Placement)):
                if out is self.lid and n not in LIDSET:
                    continue
                s = o.Shape.copy(); s.Placement = pl
                if n == 'eink_panel_ED103TC2':
                    f = fpc.copy(); f.Placement = pl.multiply(f.Placement); s = s.cut(f)
                out[n] = s
        self.base = [n for n in self.sh if n not in LIDSET]
        self.ay, self.az = W.M['hinge_axis'][0] * L['s'], W.M['hinge_axis'][1] * L['s']
        self.up = L['T'].pl.Rotation.multVec(V(0, 0, 1))


def jobs(names):
    """every test as its own job; none depends on another"""
    names = [n for n in NAMES if n in names]
    base = [n for n in names if n not in LIDSET]
    out = [('pair', a, b) for i, a in enumerate(names) for b in names[i + 1:] if frozenset((a, b)) not in EXPECTED]
    out += [('sweep', ang, ln, bn) for ang in SWEEP for ln in names if ln in LIDSET for bn in base]
    # assembly order: the carrier lowered onto its posts, then the deck over it (the cable keep-outs are left out)
    out += [('drop', what, d, an, bn) for what, moving, absent in DROP_STEPS for d in DROP for an in moving if an in names
            for bn in base if bn not in moving and bn not in absent and not bn.startswith('KEEPOUT')]
    return out


def run_job(p, job):
    """-> (overlap volume, where, the overlap solid or None); volume -1 = the boolean failed"""
    kind = job[0]
    if kind == 'pair':
        a, b = p.sh[job[1]], p.sh[job[2]]
    elif kind == 'sweep':
        a = p.lid[job[2]].copy(); b = p.sh[job[3]]
        a.transformShape(App.Placement(V(0, 0, 0), App.Rotation(V(1, 0, 0), -job[1]), V(0, p.ay, p.az)).toMatrix())
    else:
        a = p.sh[job[3]].copy(); a.translate(p.up * job[2]); b = p.sh[job[4]]
    if not a.BoundBox.intersect(b.BoundBox):
        return 0.0, '', None
    try:
        c = a.common(b)
    except Exception as e:
        return -1.0, 'boolean failed: %s' % e, None
    if c.Volume <= MIN_VOL:
        return c.Volume, '', None
    bb = c.BoundBox
    return c.Volume, 'x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f' % (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax), c


def report(host, hits, out_dir):
    """hits: [(job, volume, where)].  Writes interference.md -> (clashes, sweep hits, drop-in hits)"""
    res = [j[1:] + (v, w) for j, v, w in hits if j[0] == 'pair']
    sweep = [j[1:] + (v,) for j, v, w in hits if j[0] == 'sweep']
    drop = [j[1:] + (v,) for j, v, w in hits if j[0] == 'drop']
    lines = ['# Interference, host=%s (closed assembly, real geometry)' % host, '',
             'The panel is checked WITHOUT its FPC tail: the FPC is modelled flat and its fold/route is on hold.', '',
             '| A | B | overlap mm³ | where |', '|---|---|---|---|']
    lines += ['| %s | %s | %.1f | %s |' % r for r in sorted(res, key=lambda r: -r[2])] or ['| — | — | — | none |']
    lines += ['', '## Lid opening sweep', '']
    lines += ['- %d°: %s hits %s (%.1f mm³)' % t for t in sweep] or ['- no collisions']
    lines += ['', '## Drop-in: the carrier onto its posts (adapter already clipped in), then the deck over both', '']
    lines += ['- %s, %d mm up: %s hits %s (%.1f mm³)' % t for t in drop] or ['- no collisions']
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, 'interference.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    print('clash check done: %d clashes, %d sweep hits, %d drop-in hits' % (len(res), len(sweep), len(drop)))
    return res, sweep, drop


def check(doc, L):
    """one process, slow (about 20 min); check_parallel.py runs the same jobs on several cores"""
    import build_case as W
    G = W._gui()
    p = Parts(doc, L)
    W.step('clash check: %d parts' % len(p.sh))
    hits = []
    for job in jobs(p.sh):
        v, where, c = run_job(p, job)
        if v > MIN_VOL or v < 0:
            hits.append((job, v, where))
            if job[0] == 'pair' and c:
                o = doc.addObject('Part::Feature', ('CLASH_%s__%s' % job[1:])[:60]); o.Shape = c
                if G:
                    o.ViewObject.ShapeColor = (1.0, 0.0, 0.0)
        if G:
            G.updateGui()
    doc.recompute()
    try:
        doc.saveAs(os.path.join(W.HERE, W.DOC_NAME + '.FCStd'))
    except Exception:
        pass
    res, sweep, drop = report(L['P']['host'], hits, W.OUT)
    return res, sweep
