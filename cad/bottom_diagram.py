# -*- coding: utf-8 -*-
"""
bottom_diagram.py -- out/bottom_hardware.pdf: the inside of the case bottom from above, with every screw, insert and hex
standoff marked, and a second page with the stacks and all positions. The build writes it from the model's own numbers.

The PDF is written here directly (vector, Letter landscape, two pages), so it needs nothing but FreeCAD.
"""
import math

import FreeCAD as App

from parts import PARTS

V = App.Vector
MM = 72 / 25.4
PAGE = (279.4, 215.9)
BLACK, GREY, LIGHT, WALL, GREEN = (0, 0, 0), (0.45, 0.45, 0.45), (0.8, 0.8, 0.8), (0.86, 0.86, 0.86), (0.70, 0.88, 0.70)


class Pdf:
    """just enough PDF: mm from the bottom left, Helvetica"""
    def __init__(self):
        self.pages = []

    def page(self):
        self.c = []; self.pages.append(self.c)

    def style(self, line=BLACK, fill=None, w=0.2, dash=None):
        self.c.append('%.3f %.3f %.3f RG %.3f w [%s] 0 d' % (tuple(line) + (w * MM, ' '.join('%.2f' % (d * MM) for d in dash or ()))))
        if fill:
            self.c.append('%.3f %.3f %.3f rg' % tuple(fill))

    def paths(self, loops, op='S', close=True):
        """op: S stroke, f* fill, B* both (even-odd)"""
        for l in loops:
            self.c.append(' '.join('%.3f %.3f %s' % (x * MM, y * MM, 'l' if i else 'm') for i, (x, y) in enumerate(l)) + (' h' if close else ''))
        self.c.append(op)

    def ngon(self, x, y, r, n=48, op='S', turn=0.0):
        self.paths([[(x + r * math.cos(turn + 2 * math.pi * i / n), y + r * math.sin(turn + 2 * math.pi * i / n)) for i in range(n)]], op)

    def rect(self, x0, y0, x1, y1, op='S'):
        self.paths([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], op)

    @staticmethod
    def width(s, size):
        """mm; Helvetica's own widths, near enough for centring"""
        return sum(0.278 if ch in " .,:;'()/|ijltfI-" else 0.833 if ch in 'MmW' else 0.68 if ch.isupper() else 0.54 for ch in s) * size / MM

    def text(self, x, y, s, size=8, bold=False, color=BLACK, at=0.0):
        """at: 0 = starts at x, 0.5 = centred, 1 = ends at x"""
        x -= at * self.width(s, size)
        esc = s.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
        self.c.append('%.3f %.3f %.3f rg BT /%s %.1f Tf %.3f %.3f Td (%s) Tj ET' % (tuple(color) + ('F2' if bold else 'F1', size, x * MM, y * MM, esc)))

    def save(self, path, title):
        n = len(self.pages); objs = ['<< /Type /Catalog /Pages 2 0 R >>',
                                     '<< /Type /Pages /Count %d /Kids [%s] >>' % (n, ' '.join('%d 0 R' % (6 + 2 * i) for i in range(n))),
                                     '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>',
                                     '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>',
                                     '<< /Title (%s) >>' % title]
        for i, c in enumerate(self.pages):
            objs.append('<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %.2f %.2f] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents %d 0 R >>'
                        % (PAGE[0] * MM, PAGE[1] * MM, 7 + 2 * i))
            s = '\n'.join(c)
            objs.append('<< /Length %d >>\nstream\n%s\nendstream' % (len(s.encode('cp1252')), s))
        out = b'%PDF-1.4\n'; pos = []
        for i, o in enumerate(objs):
            pos.append(len(out)); out += ('%d 0 obj\n%s\nendobj\n' % (i + 1, o)).encode('cp1252')
        xref = len(out)
        out += ('xref\n0 %d\n0000000000 65535 f \n' % (len(objs) + 1) + ''.join('%010d 00000 n \n' % p for p in pos) +
                'trailer\n<< /Size %d /Root 1 0 R /Info 5 0 R >>\nstartxref\n%d\n%%%%EOF\n' % (len(objs) + 1, xref)).encode('cp1252')
        with open(path, 'wb') as f:
            f.write(out)


def hardware(L):
    """[group]: everything that is screwed into, onto or through the case bottom; at = [(code, x, y, z of the seat)]"""
    T, P = L['T'], L['P']; g = lambda u, v, w: tuple(T.g(u, v, w)); tilt = L['tilt_bosses']
    num = lambda c, pts: [('%s%d' % (c, i + 1),) + tuple(p) for i, p in enumerate(sorted(pts, key=lambda p: (round(p[1] / 12), p[0])))]
    mounts = [m for m in L['plate_mounts'] if m['populated']]
    front, back = P['kb_standoffs']; lo = min(m['v'] for m in mounts)
    F = num('F', [g(m['u'], m['v'], m['w_top']) for m in mounts if m['v'] < lo + 1])
    K = num('K', [g(m['u'], m['v'], m['w_top']) for m in mounts if m['v'] > lo + 1])
    from build_case import M
    s, X, B = L['s'], L['fx'], M['back_panel']
    ins = 'M2.5 brass insert'
    return [
        dict(key='F', name='Keyboard, front pair', hexes=front, at=F, color=(0.80, 0.10, 0.10),
             lines=['%d mm hex standoff, M2.5 F-F, %.1f mm hex' % (front, P['standoff_af']), 'M2.5 × 5 flat head below + M2.5 × 5 on top']),
        dict(key='K', name='Keyboard, back pair', hexes=back, at=K, color=(0.90, 0.45, 0.0),
             lines=['%d mm hex standoff, M2.5 F-F, %.1f mm hex' % (back, P['standoff_af']), 'M2.5 × 5 flat head below + M2.5 × 5 on top']),
        dict(key='T', name='Detour board', at=num('T', [g(b['u'], b['v'], b['w1']) for b in tilt if b['kind'] == 'detour']), color=(0.45, 0.15, 0.65),
             lines=['M2 brass insert', 'M2 × 6 flat head']),
        dict(key='B', name='Battery board', at=num('B', [(b['x'], b['y'], b['z1']) for b in L['bosses'] if b['kind'] == 'batt']), color=(0.0, 0.50, 0.20),
             lines=[ins, 'M2.5 × 5 flat head']),
        dict(key='C', name='CM4 carrier', at=num('C', [g(b['u'], b['v'], b['w1']) for b in tilt if b['kind'] == 'cm4']), color=(0.0, 0.35, 0.80),
             lines=[ins + ' in the tall post', 'M2.5 × 5 flat head']),
        dict(key='D', name='Steel deck', at=num('D', [g(u, v, L['deck']['w'][0]) for u, v in L['deck_posts']]), color=(0.10, 0.10, 0.10),
             lines=[ins, 'M2.5, 5 mm long, flat under the head', '(head lower than 1.49 mm)']),
        dict(key='P', name='Back panel', at=num('P', [(X(x * s), 0.0, z * s) for x, z in B['screws']]), color=(0.55, 0.35, 0.10),
             lines=['straight into the plastic, no insert:', 'Ø%.1f hole through the back wall' % (2 * 1.0 * s)]),
    ]


def loops_at(shape, z):
    return [[(p.x, p.y) for p in w.discretize(Deflection=0.05)] for w in shape.slice(V(0, 0, 1), z)]


def mark(p, k, x, y, r=1.7):
    if k.get('hexes'):
        p.style(k['color'], (1, 1, 1), 0.55); p.ngon(x, y, r * 1.25, 6, 'B*', math.pi / 6)
    else:
        p.style(k['color'], (1, 1, 1), 0.45); p.ngon(x, y, r, op='B*')
    p.style(k['color'], k['color'], 0.1); p.ngon(x, y, 0.55, op='f*')


def plan(p, L, shape, boxes, groups):
    b = shape.BoundBox; sc = 0.62; ox, oy = 14 - b.XMin * sc, 36 - b.YMin * sc
    q = lambda x, y: (ox + x * sc, oy + y * sc); m = lambda ls: [[q(*a) for a in l] for l in ls]
    p.text(14, 201, 'Inktop: case bottom, inside, seen from above', 15, True)
    p.text(14, 195.5, 'Screws, inserts and hex standoffs. Hinge side at the top, keyboard at the bottom. Drawn from the CAD model.', 8.5, color=GREY)
    p.style(LIGHT, w=0.15); p.paths(m(loops_at(shape, 3.5)))
    p.style(GREY, WALL, 0.2); p.paths(m(loops_at(shape, 12.0)), 'B*')
    for n, t, dx, dy in (('keyboard_syndrome', 'Keyboard', .5, .5), ('detour_extension', 'Detour board', .60, .32), ('battery_board', 'Battery board', .5, .5),
                         ('cm4_carrier', 'CM4 carrier', .5, .5), ('hdmi_adapter', 'HDMI|adapter|(clips in)', .5, .5)):
        if n not in boxes:
            continue
        o = boxes[n]; p.style((0.35, 0.5, 0.65), w=0.2, dash=(1.2, 0.8)); p.rect(*(q(o.XMin, o.YMin) + q(o.XMax, o.YMax)))
        x, y = q(o.XMin + dx * o.XLength, o.YMin + dy * o.YLength); ls = t.split('|'); size = 7 if len(ls) > 1 else 9
        for i, l in enumerate(ls):
            p.text(x, y + ((len(ls) - 1) / 2 - i) * 2.8 - 1, l, size, color=(0.35, 0.5, 0.65), at=0.5)
    T = L['T']
    for k in L['plate_mounts']:                         # the holes that stay empty
        if not k['populated']:
            c = T.g(k['u'], k['v'], k['w_top']); p.style(GREY, w=0.25); p.ngon(*q(c.x, c.y), r=0.9)
    for r in L['deck_ribs']:                            # deck supports on the walls
        c = [T.g(r['u'] + r['sg'] * e, r['v'] + d, L['deck']['w'][0]) for e, d in ((0, -5), (r['ext'], -5), (r['ext'], 5), (0, 5))]
        p.style(GREY, (0.93, 0.93, 0.93), 0.2); p.paths([[q(a.x, a.y) for a in c]], 'B*')
    x0, y0, x1, y1 = L['batt_corner']                   # plain supports, no screws
    p.style(GREY, GREEN, 0.25); p.rect(*(q(max(x0, L['xl']), y0) + q(x1, min(y1, L['yb']))), 'B*')
    for u, v in L['detour_props']:
        c = T.g(u, v, L['detour']['t'][2]); p.ngon(*q(c.x, c.y), r=1.25, op='B*')
    for k in groups:
        for code, x, y, z in k['at']:
            X, Y = q(x, y); right = x > b.XMax - 25 or 125 < x < 137
            mark(p, k, X, Y)
            lab = code + (' %d mm' % k['hexes'] if k.get('hexes') else '')
            if k['key'] == 'P' or k.get('hexes'):       # centred: above the back wall, below the standoffs
                p.text(X, Y + (2.6 if k['key'] == 'P' else -5.2), lab, 7.5, True, k['color'], 0.5)
            else:
                p.text(X - (6.2 if x > b.XMax - 25 and y > -160 else 2.6) if right else X + 2.6, Y - 1, lab, 7.5, True, k['color'], 1.0 if right else 0.0)
    x0, x1 = 0.0, L['width']; yd = q(0, b.YMin)[1] - 7      # overall size
    p.style(BLACK, w=0.15); p.paths([[(q(x0, 0)[0], yd), (q(x1, 0)[0], yd)]], close=False)
    for x in (x0, x1):
        p.paths([[(q(x, 0)[0], yd - 1.5), (q(x, 0)[0], yd + 5)]], close=False)
    p.text((q(x0, 0)[0] + q(x1, 0)[0]) / 2, yd - 3.6, '%.0f mm' % (x1 - x0), 8, at=0.5)
    # key
    x, y = 199, 186
    for k in groups:
        mark(p, k, x + 2.5, y + 1)
        p.text(x + 7, y, '%d × %s' % (len(k['at']), k['name']) + '  (%s1-%d)' % (k['key'], len(k['at'])), 9, True, k['color'])
        for i, l in enumerate(k['lines']):
            p.text(x + 7, y - 3.8 * (i + 1), l, 8)
        y -= 3.8 * len(k['lines']) + 7.5
    p.style(GREY, w=0.25); p.ngon(x + 2.5, y + 1, 0.9)
    p.text(x + 7, y, 'Spare keyboard plate holes: leave empty', 8, color=GREY)
    p.style(GREY, w=0.2); p.rect(x + 1, y - 5.5, x + 4, y - 3.5); p.text(x + 7, y - 5.4, 'Deck support on the wall', 8, color=GREY)
    p.style(GREY, GREEN, 0.25); p.ngon(x + 2.5, y - 10.0, 1.25, op='B*')
    p.text(x + 7, y - 11.0, 'Plain support, no screw: %d under the detour' % len(L['detour_props']), 8, color=GREY)
    p.text(x + 7, y - 14.8, 'board, 1 at the battery board\'s corner', 8, color=GREY)
    n = lambda *ks: sum(len(k['at']) for k in groups if k['key'] in ks)
    for i, l in enumerate(('Hinge pins (not shown): 2 × M3 × 40, one from each side.',
                           'In the bottom: %d M2.5 inserts, %d M2 inserts, %d hex standoffs.   M2.5 × 5 flat heads: %d.   M2 × 6 flat heads: %d.   Deck screws: %d.'
                           % (n('D', 'B', 'C'), n('T'), n('F', 'K'), n('B', 'C') + 2 * n('F', 'K'), n('T'), n('D')))):
        p.text(14, 17 - 4.2 * i, l, 8.5)
    p.text(14, 7.5, 'Page 1 of 2. Not to scale when printed (about 0.62 : 1 on Letter paper).', 7, color=GREY)


def stacks(p, L, groups):
    """page 2: sections through the two keyboard standoffs and an insert, and the table of positions"""
    P = L['P']; kb = PARTS['kb']['boxes']['plate']; tp = kb[5] - kb[2]; sc = 2.6
    p.text(14, 201, 'How each stack goes together', 15, True)
    ST, PL, BR, FL = (0.72, 0.74, 0.78), (0.35, 0.5, 0.65), (0.88, 0.70, 0.25), WALL

    def screw(x, z, up, ln=P['fh_len'], d=2.5, hd=4.7, hk=1.5):
        """flat head: z = its top face, the shank toward up"""
        p.style(BLACK, ST, 0.15)
        p.paths([[(x + a * sc, z + up * c * sc) for a, c in ((-hd / 2, 0), (hd / 2, 0), (d / 2, hk), (d / 2, ln), (-d / 2, ln), (-d / 2, hk))]], 'B*')

    def note(x, z, s, xa, color=BLACK):
        p.style(GREY, w=0.12); p.paths([[(xa, z), (x - 1, z)]], close=False); p.text(x, z - 1, s, 8, color=color)
    for name, x, key in (('Keyboard, front', 32, 0), ('Keyboard, back', 112, 1)):
        k = groups[key]; m = [a for a in L['plate_mounts'] if a['populated'] and a['L'] == k['hexes']][0]
        z = lambda w: 135 + (w - m['w_exit']) * sc; top = m['w_top'] - m['boss']; w = 9 * sc
        p.text(x - w / 2 - 6, 191, '%s (%s)' % (name, k['key']), 10, True, k['color'])
        p.style(GREY, FL, 0.2); p.rect(x - w / 2, z(m['w_exit']), x + w / 2, z(top), 'B*')
        if m['boss'] > 0:
            p.rect(x - P['plate_boss_od'] / 2 * sc, z(top) - 0.1, x + P['plate_boss_od'] / 2 * sc, z(m['w_top']), 'B*')
        p.style(GREY, (1, 1, 1), 0.15); a, c, e = P['fh_bore_d'] / 2 * sc, P['relief_m25'] / 2 * sc, P['fh_cone_d'] / 2
        p.paths([[(x - a, z(m['w_exit'])), (x + a, z(m['w_exit'])), (x + a, z(m['w_head'] + .15)), (x + c, z(m['w_head'] + e - c / sc)), (x + c, z(m['w_top'])),
                  (x - c, z(m['w_top'])), (x - c, z(m['w_head'] + e - c / sc)), (x - a, z(m['w_head'] + .15))]], 'B*')
        h = P['standoff_af'] / 2 * sc; wt = m['w_top'] + m['L']
        p.style(BLACK, BR, 0.25); p.rect(x - h, z(m['w_top']), x + h, z(wt), 'B*')
        p.style(BLACK, PL, 0.2)
        p.rect(x - w / 2, z(wt), x - c, z(wt + tp), 'B*'); p.rect(x + c, z(wt), x + w / 2, z(wt + tp), 'B*')
        screw(x, z(m['w_head']), 1); proud = (4.7 - P['relief_m25']) / 2 + (1.5 - (4.7 - 2.5) / 2)
        screw(x, z(wt + tp + proud), -1)
        xt = x + w / 2 + 6
        note(xt, z(wt + tp + proud) - 1.2, 'M2.5 × 5 flat head', x + 5)
        note(xt, z(wt) + tp / 2 * sc - 1.6, 'keyboard plate, %.1f mm' % tp, x + w / 2)
        note(xt, z(m['w_top'] + m['L'] / 2), '%d mm hex standoff' % m['L'], x + h, k['color'])
        note(xt, z(top) + (1.6 if m['boss'] > 0 else -1.5), 'case floor' + (' (%.0f mm boss)' % m['boss'] if m['boss'] > 0 else ' (%.1f mm pocket)' % -m['boss']), x + (P['plate_boss_od'] / 2 * sc if m['boss'] > 0 else w / 2))
        note(xt, z(m['w_head']) + (0.6 if m['boss'] <= 0 else -0.2), 'M2.5 × 5 flat head, from below', x + (6 if m['boss'] <= 0 else 5))
    x, z0 = 206, 148; r = 3.25 * sc                    # a printed post with an insert
    p.text(x - 18, 191, 'Boards and deck (T, B, C, D)', 10, True)
    p.style(GREY, FL, 0.2); p.rect(x - r, z0 - 13, x + r, z0 + 7.9 * sc, 'B*'); zt = z0 + 7.9 * sc
    c = P['relief_m25'] / 2 * sc
    p.style(GREY, (1, 1, 1), 0.15); p.rect(x - c, zt - (P['insert_m25'][1] + P['relief_depth']) * sc, x + c, zt, 'B*')
    p.style(BLACK, BR, 0.2); p.rect(x - 1.8 * sc, zt - 3.4 * sc, x + 1.8 * sc, zt, 'B*')
    p.style(BLACK, PL, 0.2); p.rect(x - 4 * sc, zt, x - c, zt + 1.6 * sc, 'B*'); p.rect(x + c, zt, x + 4 * sc, zt + 1.6 * sc, 'B*')
    screw(x, zt + 1.6 * sc + 1.4 * sc, -1); xt = x + 4 * sc + 5
    note(xt, zt + 1.6 * sc + 2.4, 'screw, from above (*)', x + 5)
    note(xt, zt + 1.2, 'board or steel deck', x + 4 * sc)
    note(xt, zt - 4.5, 'brass insert', x + 1.8 * sc)
    note(xt, zt - 14, 'relief hole', x + c)
    note(xt, zt - 26, 'printed post', x + r)
    p.text(x - 18, 128, '* Deck screws are flat under the head, not cone-shaped.', 7.5, color=GREY)
    # positions
    p.text(14, 121, 'Positions', 12, True)
    p.text(36, 121, 'mm from the left outside face and from the back outside face; height of the seat above the underside of the case.', 8, color=GREY)
    rows = [(k, a) for k in groups for a in k['at']]; per = math.ceil(len(rows) / 3)
    for i, (k, (code, X, Y, Z)) in enumerate(rows):
        x, y = 14 + 86 * (i // per), 109 - 5 * (i % per)
        if i % per == 0:
            for dx, s in ((44, 'from left'), (59, 'from back'), (74, 'height')):
                p.text(x + dx, y + 5.5, s, 7.5, color=GREY, at=1.0)
            p.style(LIGHT, w=0.2); p.paths([[(x, y + 4.2), (x + 76, y + 4.2)]], close=False)
        p.text(x, y, code, 8.5, True, k['color']); p.text(x + 8, y, {'F': 'hex %d mm' % k.get('hexes', 0), 'K': 'hex %d mm' % k.get('hexes', 0), 'T': 'M2 insert', 'P': 'plastic'}.get(k['key'], 'M2.5 insert'), 8)
        for dx, val in ((44, X), (59, -Y), (74, Z)):
            p.text(x + dx, y, '%.1f' % (val + 0.0), 8.5, at=1.0)
    p.text(14, 28, 'Flat-head M2.5 × 5: McMaster 92703A157 (T8).  M2 × 6: 92703A145 (T6).  Inserts: M2.5 94180A321, M2 94180A307.  Standoffs: 6 mm 95947A001, 12 mm 95947A007.', 8)
    p.text(14, 23.5, 'Still open: the deck screws\' part number, and the final insert hole sizes (the model has M2.5 Ø%.1f × %.1f and M2 Ø%.1f × %.1f).' % (P['insert_m25'] + P['insert_m2']), 8)
    p.text(14, 19, 'Don\'t countersink the keyboard plate: on the front pair the top and bottom screws would meet inside the 6 mm standoff.', 8)
    p.text(14, 7.5, 'Page 2 of 2. The sections are simplified; the standoffs, deck and carrier posts lean 6.2° with the keyboard.', 7, color=GREY)


def write(L, shape, boxes, path):
    p = Pdf(); groups = hardware(L)
    p.page(); plan(p, L, shape, boxes, groups)
    p.page(); stacks(p, L, groups)
    p.save(path, 'Inktop case bottom: screws and standoffs')
    return groups
