"""
inktop_check.py -- run with plain python3 (no FreeCAD needed).

  python3 inktop_check.py            # both layout modes
  python3 inktop_check.py deck       # one mode

Writes into ./out/:
  report_<mode>.md        stack heights + interference list
  top_<mode>.svg          plan view of bottom case and lid (lid shown closed, from above)
  side_<mode>.svg         Y-Z section showing the height stack
  deck_plate_<mode>.dxf   FR4 deck outline + holes for the laser (mm, R12)
"""
import os, sys, math
import inktop_layout as IL

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')


def boxes(L):
    """all placed component boxes in assembly coords: (group, name, box)"""
    out = []
    for g in ('kb', 'batt', 'detour'):
        for n, b in IL.PARTS[g]['boxes'].items():
            if g == 'detour' and n == 'encoder' and L['P']['detour_top'] == 'switch':
                n, b = 'switch_instead_of_encoder', (-105.0, -11.6, -1.5, -87.0, 6.4, 15.7)
            out.append((g, n, IL.xform_box(b, L[g]['place'])))
    out.append(('pi', 'board', L['pi_box']))
    d = L['deck']
    for i, r in enumerate(IL.deck_pieces(L)):
        out.append(('deck', f'plate{i}', (r[0], r[1], d['z0'], r[2], r[3], d['z1'])))
    out.append(('db', 'daughterboard (placeholder)', L['db_box']))
    for h in IL.hardware(L):
        b = h['box'] if h['kind'] == 'box' else (h['x'] - h['r'], h['y'] - h['r'], h['z0'], h['x'] + h['r'], h['y'] + h['r'], h['z1'])
        out.append(('hw', h['name'], b))
    for n, b in IL.PARTS['panel']['boxes'].items():
        out.append(('panel', n, IL.xform_box(b, L['panel']['place'])))
    for n, b in IL.PARTS['mb']['boxes'].items():
        out.append(('mb', n, IL.xform_box(b, L['mb']['place'])))
    for n, b in IL.PARTS['adapter']['boxes'].items():
        out.append(('adapter', n, IL.xform_box(b, L['adapter']['place'])))
    return out


def boss_boxes(L):
    out = []
    for b in L['bosses']:
        r = b['od'] / 2
        if b['kind'] == 'kb_plate':
            y0, y1 = sorted(b['col_y'])
            out.append(('boss', 'kb_plate column', (b['x'] - r, y0, b['z0'], b['x'] + r, y1, b['cap0'])))
            out.append(('boss', 'kb_plate cap', (b['x'] - r, b['y'] - r, b['cap0'], b['x'] + r, b['y'] + r, b['z1'])))
        elif 'clip_ymin' in b:
            out.append(('boss', b['kind'] + ' (D-cut)', (b['x'] - r, max(b['y'] - r, b['clip_ymin']), b['z0'], b['x'] + r, b['y'] + r, b['z1'])))
        else:
            out.append(('boss', b['kind'], (b['x'] - r, b['y'] - r, b['z0'], b['x'] + r, b['y'] + r, b['z1'])))
    for b in L['lid_bosses']:
        r = b['od'] / 2
        out.append(('lidboss', b['kind'], (b['x'] - r, b['y'] - r, b['z0'], b['x'] + r, b['y'] + r, b['z1'])))
    return out


def ov(a, b, tol=0.05):
    d = [min(a[3 + i], b[3 + i]) - max(a[i], b[i]) for i in range(3)]
    return d if all(x > tol for x in d) else None


def check(L):
    P = L['P']
    W = P['wall']
    comps = boxes(L)
    bb = boss_boxes(L)
    issues = []
    # component vs component
    for i in range(len(comps)):
        for j in range(i + 1, len(comps)):
            gi, ni, a = comps[i]; gj, nj, b = comps[j]
            if gi == gj:
                continue
            d = ov(a, b)
            if d:
                issues.append(f"{gi}.{ni}  x  {gj}.{nj}   overlap {d[0]:.1f} x {d[1]:.1f} x {d[2]:.1f}")
    # boss vs component
    for g, n, a in bb:
        for gj, nj, b in comps:
            if g == 'boss' and gj in ('panel', 'mb', 'adapter'):
                continue
            if g == 'lidboss' and gj not in ('panel', 'mb', 'adapter'):
                continue

            d = ov(a, b)
            if d:
                issues.append(f"{g}:{n} @({a[0] + (a[3] - a[0]) / 2:.1f},{a[1] + (a[4] - a[1]) / 2:.1f})  x  {gj}.{nj}"
                              f"   overlap {d[0]:.1f} x {d[1]:.1f} x {d[2]:.1f}")
    # inside the shell?
    inner_b = (W, W, P['floor_t'], L['case_x'] - W, L['case_y'] - W, L['base_h'])
    for g, n, b in comps:
        if (g, n) in (('panel', 'fpc_unfolded'), ('panel', 'fpc_parts'), ('adapter', 'fpc_stubs')):
            continue   # modelled flat/straight; real cables fold -- listed as notes instead
        if g in ('panel', 'mb', 'adapter'):
            lim = (W, W, L['lid_shell_z0'] - P['bezel_t'], L['case_x'] - W, L['lid_y'] - W, L['lid_inner_top'])
        else:
            lim = inner_b
            if P['detour_mode'] == 'rear_strip' and g in ('detour', 'deck'):
                lim = inner_b[:5] + (L['base_h'] + L['lid_h'] + 5,)
        bad = [k for k in range(3) if b[k] < lim[k] - 0.05] + [k + 3 for k in range(3) if b[k + 3] > lim[k + 3] + 0.05]
        if bad:
            ax = ['-X', '-Y', '-Z', '+X', '+Y', '+Z']
            s = ', '.join(f"{ax[k]} by {abs(b[k] - lim[k]):.1f}" for k in bad)
            issues.append(f"{g}.{n} pokes outside its shell: {s}")
    # rear_strip: lid sweeping open about the hinge edge vs the detour
    if P['detour_mode'] == 'rear_strip':
        h = L['lid_h']
        zlow = L['base_h'] + h * math.cos(math.radians(130))
        for g, n, b in comps:
            if g == 'detour' and b[1] < L['hinge_y'] + h and b[5] > zlow:
                issues.append(f"lid opening to 130deg sweeps Y<{L['hinge_y'] + h:.1f}, Z>{zlow:.1f}: hits detour.{n} "
                              f"(front edge Y={b[1]:.1f}, top Z={b[5]:.1f}) -> needs hinge offset or deeper strip")
    return issues


# ---------------------------------------------------------------------------- SVG
COL = dict(db='#17becf', hw='#555', kb='#4c78a8', batt='#e45756', pi='#54a24b', detour='#b279a2', deck='#9d755d',
           panel='#7f7f7f', mb='#f58518', adapter='#eeca3b', boss='#222', lidboss='#222')


def svg_top(L, path):
    s = 3.0
    pad = 20
    cx, cy = L['case_x'], L['case_y']
    W = L['P']['wall']
    Wd = cx * s + 2 * pad
    H = cy * s + 2 * pad
    tot_w = Wd * 2 + 20

    def R(b, ox, col, op=0.35, dash=None, sw=1):
        x0, y0, x1, y1 = b[0], b[1], b[3] if len(b) == 6 else b[2], b[4] if len(b) == 6 else b[3]
        d = f' stroke-dasharray="{dash}"' if dash else ''
        return (f'<rect x="{ox + pad + x0 * s:.1f}" y="{pad + (cy - y1) * s:.1f}" width="{(x1 - x0) * s:.1f}" '
                f'height="{(y1 - y0) * s:.1f}" fill="{col}" fill-opacity="{op}" stroke="{col}" stroke-width="{sw}"{d}/>')

    def C(x, y, r, ox, col, fill='none'):
        return f'<circle cx="{ox + pad + x * s:.1f}" cy="{pad + (cy - y) * s:.1f}" r="{r * s:.1f}" fill="{fill}" stroke="{col}" stroke-width="1"/>'

    def T(x, y, t, ox, size=11, col='#000'):
        return f'<text x="{ox + pad + x * s:.1f}" y="{pad + (cy - y) * s:.1f}" font-size="{size}" fill="{col}" font-family="sans-serif">{t}</text>'

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{tot_w:.0f}" height="{H + 30:.0f}" viewBox="0 0 {tot_w:.0f} {H + 30:.0f}">',
         '<rect width="100%" height="100%" fill="#fff"/>']
    # ---- base
    ox = 0
    o.append(R((0, 0, cx, cy), ox, '#000', 0.03, sw=1.5))
    o.append(R((W, W, cx - W, cy - W), ox, '#000', 0.0, dash='4 3'))
    if L['strip_d']:
        o.append(f'<line x1="{pad}" y1="{pad + (cy - L["hinge_y"]) * s}" x2="{pad + cx * s}" y2="{pad + (cy - L["hinge_y"]) * s}" stroke="#c00" stroke-dasharray="6 3"/>')
        o.append(T(cx - 40, L['hinge_y'] + 1, 'hinge line', ox, 10, '#c00'))
    for g, n, b in boxes(L):
        if g in ('panel', 'mb', 'adapter'):
            continue
        if g == 'deck':
            o.append(R(b, ox, COL[g], 0.10, sw=0.5))
            continue
        if g in ('db', 'hw'):
            o.append(R(b, ox, COL[g], 0.4))
            continue
        if n in ('pcb', 'board', 'keycaps', 'holders', 'encoder', 'oled', 'barrel', 'header_2x9', 'jst_top'):
            o.append(R(b, ox, COL[g], 0.25 if n != 'pcb' else 0.12))
    for b in L['bosses']:
        o.append(C(b['x'], b['y'], b['od'] / 2, ox, '#000', '#ffffffaa'))
        o.append(C(b['x'], b['y'], IL.insert(L['P'], b['thread'])[0] / 2, ox, '#000'))
    for (x, y) in L['detour_holes']:
        o.append(C(x, y, 1.1, ox, COL['detour']))
    sl = L['deck'].get('slot')
    if sl:
        o.append(R((sl[0], sl[1], sl[2], sl[3]), ox, COL['deck'], 0.3))
    p = L['plug']
    o.append(f'<line x1="{pad + (p["x"] - p["d"] / 2) * s}" y1="{pad}" x2="{pad + (p["x"] + p["d"] / 2) * s}" y2="{pad}" stroke="#c00" stroke-width="5"/>')
    lab = [('keyboard', L['kb']['place']['t'][0] - 20, L['kb']['place']['t'][1]),
           ('battery', L['batt']['place']['t'][0] + 35, L['batt_front'] + 40),
           ('Pi (placeholder)', L['pi_box'][0] + 10, L['pi_box'][1] + 28),
           ('detour', L['detour']['place']['t'][0] - 10, L['detour']['place']['t'][1] + 5)]
    for t, x, y in lab:
        o.append(T(x, y, t, ox, 13))
    o.append(T(0, -6, f'BOTTOM CASE  {cx:.1f} x {cy:.1f} x {L["base_h"]:.1f}  (DC plug hole = red bar on back wall)', ox, 13))
    # ---- lid
    ox = Wd + 20
    ly = L['lid_y']
    o.append(R((0, 0, cx, ly), ox, '#000', 0.03, sw=1.5))
    o.append(R((W, W, cx - W, ly - W), ox, '#000', 0.0, dash='4 3'))
    pr = L['panel_rect']
    o.append(R((pr[0], pr[1], pr[2], pr[3]), ox, COL['panel'], 0.15))
    w = L['window']
    o.append(R((w[0], w[1], w[2], w[3]), ox, '#222', 0.08, dash='3 2'))
    for g, n, b in boxes(L):
        if g == 'panel' and n == 'fpc_unfolded':
            o.append(R(b, ox, COL['panel'], 0.4))
        if g in ('mb', 'adapter') and n in ('pcb', 'connectors', 'usb_c', 'side_buttons', 'fpc_50p'):
            o.append(R(b, ox, COL[g], 0.3))
    for b in L['lid_bosses']:
        o.append(C(b['x'], b['y'], b['od'] / 2, ox, '#000', '#ffffffaa'))
    for bc in (L['btn_cut'], L['led_cut']):
        o.append(R((bc[0], bc[1], bc[2], bc[3]), ox, '#c00', 0.25))
    o.append(T(pr[0] + 60, pr[1] + 30, 'e-ink active window', ox, 13))
    o.append(T(L['mb_box'][0] + 10, L['mb_box'][1] + 40, 'mb_r1p3', ox, 13))
    o.append(T(L['adapter_box'][0] + 3, L['adapter_box'][1] + 20, 'adapter', ox, 13))
    o.append(T(pr[0] + 40, pr[3] + 8, 'panel FPC (shown unfolded)', ox, 11))
    o.append(T(0, -6, f'TOP CASE (lid, closed, seen from above)  {cx:.1f} x {ly:.1f} x {L["lid_h"]:.1f}', ox, 13))
    o.append(T(-pad / s + 1, -pad / s - 7, 'back / hinge at top of each view;  red boxes on lid = Modos button + LED cut-outs', 0, 11))
    o.append('</svg>')
    open(path, 'w').write('\n'.join(o))


def svg_side(L, path):
    s = 3.0; pad = 30
    cy = L['case_y']; zmax = L['base_h'] + L['lid_h'] + 5
    Wd = cy * s + 2 * pad + 160; H = zmax * s + 2 * pad
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd:.0f}" height="{H:.0f}" viewBox="0 0 {Wd:.0f} {H:.0f}">',
         '<rect width="100%" height="100%" fill="#fff"/>']

    def R(y0, z0, y1, z1, col, op=0.35, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        return (f'<rect x="{pad + y0 * s:.1f}" y="{pad + (zmax - z1) * s:.1f}" width="{(y1 - y0) * s:.1f}" '
                f'height="{(z1 - z0) * s:.1f}" fill="{col}" fill-opacity="{op}" stroke="{col}"{d}/>')

    def T(y, z, t, size=11, col='#000'):
        return f'<text x="{pad + y * s:.1f}" y="{pad + (zmax - z) * s:.1f}" font-size="{size}" fill="{col}" font-family="sans-serif">{t}</text>'

    o.append(R(0, 0, cy, L['base_h'], '#000', 0.03))
    o.append(R(0, L['base_h'], L['lid_y'], L['base_h'] + L['lid_h'], '#000', 0.03))
    for g, n, b in boxes(L):
        o.append(R(b[1], b[2], b[4], b[5], COL[g], 0.25))
    o.append(f'<line x1="{pad}" y1="{pad + (zmax - L["base_h"]) * s}" x2="{pad + cy * s}" y2="{pad + (zmax - L["base_h"]) * s}" stroke="#c00" stroke-dasharray="5 3"/>')
    ys = cy + 4
    for z, t in sorted([(L['kb_cap_top'], 'kb keycaps'), (L['batt_top'], '18650 tops'), (L['pi_top'], 'Pi top'),
                        (L['deck']['z1'], 'deck top'), (L['detour_cap_top'], 'detour keycaps'),
                        (L['enc_top'], 'detour switch/knob top'), (L['base_h'], 'base_h / bezel'),
                        (L['base_h'] + L['lid_h'], 'lid top')]):
        zl = z if 'zl_prev' not in dir() or z - zl_prev >= 4.5 else zl_prev + 4.5
        zl_prev = zl
        o.append(T(ys, zl - 1, f'{z:5.1f}  {t}', 11))
    o.append(T(0, zmax - 3, f'SIDE SECTION (Y-Z, all parts projected)  front at left, hinge at right   mode={L["P"]["detour_mode"]}', 13))
    o.append('</svg>')
    open(path, 'w').write('\n'.join(o))


# ---------------------------------------------------------------------------- DXF
class DXF:
    def __init__(self):
        self.e = []

    def line(self, a, b, layer='CUT'):
        self.e.append(f"0\nLINE\n8\n{layer}\n10\n{a[0]:.3f}\n20\n{a[1]:.3f}\n30\n0\n11\n{b[0]:.3f}\n21\n{b[1]:.3f}\n31\n0")

    def arc(self, x, y, r, a0, a1, layer='CUT'):
        self.e.append(f"0\nARC\n8\n{layer}\n10\n{x:.3f}\n20\n{y:.3f}\n30\n0\n40\n{r:.3f}\n50\n{a0:.3f}\n51\n{a1:.3f}")

    def circ(self, x, y, r, layer='CUT'):
        self.e.append(f"0\nCIRCLE\n8\n{layer}\n10\n{x:.3f}\n20\n{y:.3f}\n30\n0\n40\n{r:.3f}")

    def rect(self, a, b, c, d):
        self.line((a, b), (c, b)); self.line((c, b), (c, d)); self.line((c, d), (a, d)); self.line((a, d), (a, b))

    def save(self, path):
        open(path, 'w').write("0\nSECTION\n2\nHEADER\n9\n$INSUNITS\n70\n4\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n"
                              + "\n".join(self.e) + "\n0\nENDSEC\n0\nEOF\n")


def cut_with_notches(D, cut, holes, r, ox, oy):
    """keyboard cut-out rectangle; any screw hole that would break into it becomes a U-notch"""
    a, b, c, d = cut
    top = sorted(x for x, y in holes if y > d - r - 0.3)
    bot = sorted(x for x, y in holes if y < b + r + 0.3)
    hy_t = {x: y for x, y in holes if y > d - r - 0.3}
    hy_b = {x: y for x, y in holes if y < b + r + 0.3}
    # bottom edge left->right
    x = a
    for hx in bot:
        hy = hy_b[hx]
        D.line((x - ox, b - oy), (hx - r - ox, b - oy))
        D.line((hx - r - ox, b - oy), (hx - r - ox, hy - oy))
        D.arc(hx - ox, hy - oy, r, 180, 360)
        D.line((hx + r - ox, hy - oy), (hx + r - ox, b - oy))
        x = hx + r
    D.line((x - ox, b - oy), (c - ox, b - oy))
    D.line((c - ox, b - oy), (c - ox, d - oy))
    x = a
    for hx in top:
        hy = hy_t[hx]
        D.line((x - ox, d - oy), (hx - r - ox, d - oy))
        D.line((hx - r - ox, d - oy), (hx - r - ox, hy - oy))
        D.arc(hx - ox, hy - oy, r, 0, 180)
        D.line((hx + r - ox, hy - oy), (hx + r - ox, d - oy))
        x = hx + r
    D.line((x - ox, d - oy), (c - ox, d - oy))
    D.line((a - ox, d - oy), (a - ox, b - oy))
    others = [(x, y) for x, y in holes if b + r + 0.3 <= y <= d - r - 0.3]
    return others


def dxf_deck(L, path):
    d = L['deck']
    x0, y0, x1, y1 = d['rect']
    D = DXF()
    D.rect(0, 0, x1 - x0, y1 - y0)
    for (x, y) in d['posts']:
        D.circ(x - x0, y - y0, L['P']['relief_m25'] / 2)
    for (x, y) in L['detour_holes']:
        D.circ(x - x0, y - y0, L['P']['relief_m2'] / 2)
    if d.get('slot'):
        a, b, c, e = d['slot']
        D.rect(a - x0, b - y0, c - x0, e - y0)
    if d.get('kb_cut'):
        r = L['P']['relief_m25'] / 2
        for (x, y) in cut_with_notches(D, d['kb_cut'], d['kb_holes'], r, x0, y0):
            D.circ(x - x0, y - y0, r)
        for e in d.get('ear_cuts', []):   # PCB-ear notches, drawn as rectangles overlapping the cut-out
            D.rect(e[0] - x0, e[1] - y0, e[2] - x0, e[3] - y0)
    D.save(path)


def dxf_bezel(L, path):
    D = DXF()
    D.rect(0, 0, L['case_x'], L['bezel_back'])
    D.rect(*L['window'])
    for (x, y) in L['bezel_screws']:
        D.circ(x, y, 1.2)
    D.save(path)


def report(L, issues):
    P = L['P']
    r = [f"# Inktop layout report — mode `{P['detour_mode']}`", '',
         IL.describe(L), '',
         '## Height stack (Z, mm above the table, lid closed)', '',
         '| item | z |', '|---|---|']
    for z, t in [(P['floor_t'], 'floor top'), (L['kb']['place']['t'][2], 'keyboard PCB bottom'),
                 (L['kb_plate_top'], 'keyboard plate top'), (L['kb_cap_top'], 'keyboard keycap tops'),
                 (L['batt']['place']['t'][2], 'battery PCB bottom'), (L['batt_top'], '18650 tops'),
                 (L['pi_top'], 'Pi tallest part (placeholder)'), (L['deck']['z0'], 'deck underside'),
                 (L['deck']['z1'], 'deck top'), (L['detour']['place']['t'][2], 'detour PCB bottom'),
                 (L['detour_cap_top'], 'detour keycap tops'), (L['enc_top'], 'detour switch-or-knob top'),
                 (L['base_h'], 'bottom case top = bezel underside'), (L['lid_shell_z0'], 'lid shell starts (above bezel)'),
                 (L['board_bot'], 'Modos boards underside'), (L['lid_inner_top'], 'lid inner back'),
                 (L['lid_top'], 'lid outer back')]:
        r.append(f'| {t} | {z:.1f} |')
    r += ['', f"Plug hole in back wall: centre X={L['plug']['x']:.1f}, Z={L['plug']['z']:.1f}, Ø{L['plug']['d']:.1f}", '',
          '## Interferences / out-of-shell (axis-aligned boxes, so conservative)', '']
    r += [f'- {i}' for i in issues] or ['- none']
    return '\n'.join(r) + '\n'


VARIANTS = {
    'full': dict(),                                   # round-2 default: full deck, plate mounted from above
    'partial': dict(deck_style='partial'),            # keyboard board-mounted from below
    'rear_strip': dict(detour_mode='rear_strip'),     # thin alternative
}


def run(name):
    os.makedirs(OUT, exist_ok=True)
    L = IL.compute(**VARIANTS[name])
    issues = check(L)
    open(os.path.join(OUT, f'report_{name}.md'), 'w').write(report(L, issues))
    svg_top(L, os.path.join(OUT, f'top_{name}.svg'))
    svg_side(L, os.path.join(OUT, f'side_{name}.svg'))
    dxf_deck(L, os.path.join(OUT, f'deck_plate_{name}.dxf'))
    dxf_bezel(L, os.path.join(OUT, 'bezel_FR4.dxf'))
    print(IL.describe(L))
    for i in issues:
        print('   !', i)


if __name__ == '__main__':
    for m in (sys.argv[1:] or list(VARIANTS)):
        run(m)
