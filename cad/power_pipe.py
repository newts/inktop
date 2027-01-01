# -*- coding: utf-8 -*-
"""
power_pipe.py -- power button and its LED in the deck, over the battery board's tact switch (front left corner of the board).

One printed holder snaps into a slot in the deck, like the battery light pipe's.  Two pieces of the same acrylic sheet stand in it:
the LED's pipe, clipped in, and the button, which slides and rests on the switch.  Pushed in, the button is level with the LED's pipe.

Local frame: a = along the row (+ toward the hinge), w = from the deck's top, thickness across the row (u).
"""
import math
import FreeCAD as App
import Part

V = App.Vector
BLOCK = 9.3             # depth of the guide block below the deck top; the ears start here
EAR = (1.9, 7.0)        # ear outside each piece (width, height) that the holder's clip catches


def layout(L, P, T, zp0, pcb_t):
    bx0, bx1 = P['pb_switch'][0], P['pb_led'][0]
    by = (P['pb_switch'][1] + P['pb_led'][1]) / 2; t = L['batt']['t']
    zs, zl = t[2] + P['pb_switch_top'], t[2] + pcb_t + P['lp_led_gap']
    vb, vl = T.l(t[0] + by, t[1] - bx0, zs).y, T.l(t[0] + by, t[1] - bx1, zl).y
    wb, wl = P['pb_w'] / 2, P['lp_tooth'] / 2
    vc = (vb - wb + vl + wl) / 2
    sa, ca = math.sin(T.a), math.cos(T.a); dw1 = L['deck']['w'][1]
    foot = lambda z: lambda a: (z - zp0 - (vc + a) * sa) / ca - dw1
    half = vl + wl - vc
    L['pb'] = dict(u=t[0] + by, v=vc, button=vb - vc, led=vl - vc, half=half, foot_b=foot(zs), foot_l=foot(zl))
    if half + 3.6 > P['pb_slot'][0] / 2 + 1e-2:
        L['notes'].append('power button: the row is too long for pb_slot (needs %.1f)' % (2 * half + 7.2))


def prism(L, pts, t):
    Q = L['pb']; w1 = L['deck']['w'][1]
    p = [V(Q['u'] - t / 2, Q['v'] + a, w1 + w) for a, w in pts]
    return Part.Face(Part.makePolygon(p + p[:1])).extrude(V(t, 0, 0))


def piece(c, h, top, dome, sg, ear_top, foot):
    """outline of one piece: a bar with a rounded top, one ear on its outer side (sg), foot parallel to the battery PCB"""
    R = (h * h + dome * dome) / (2 * dome); b = math.asin(h / R); n = 12
    arc = [(c + R * math.sin(b * (2 * k / n - 1)), top - R * (1 - math.cos(b * (2 * k / n - 1)))) for k in range(n + 1)]
    o = c + sg * h; e = o + sg * EAR[0]; ch = 1.0
    ear = [(o, ear_top), (e - sg * ch, ear_top), (e, ear_top - ch), (e, ear_top - EAR[1]), (o, ear_top - EAR[1])]
    if sg > 0:
        return arc + ear + [(o, foot(o)), (c - h, foot(c - h))]
    return arc + [(c + h, foot(c + h)), (o, foot(o))] + ear[::-1]


def outlines(L):
    P, Q = L['P'], L['pb']
    return (piece(Q['button'], P['pb_w'] / 2, P['pb_top'], P['pb_dome'], -1, -BLOCK - P['pb_up'], Q['foot_b']),
            piece(Q['led'], P['lp_tooth'] / 2, P['pb_top'] - P['pb_travel'], P['pb_dome'], 1, -BLOCK, Q['foot_l']))


def holder(L):
    """as lightpipe_holder() in build_case.py, with two windows: a tight one for the LED's pipe, a loose one for the button"""
    P, Q = L['P'], L['pb']; f, fs, t = P['lp_fit'], P['pb_slide'], P['deck_t']
    half, B = Q['half'], P['pb_slot'][1] - 2 * f
    top, z = P['pb_flange'], -BLOCK
    A = P['pb_slot'][0] / 2 - f; at, ct, ft = 0.85, 0.8, 0.9
    bl = half + f + 1.0
    poly = lambda sg, pts: prism(L, [(sg * a, w) for a, w in pts], B)
    r = lambda sg, a0, w0, a1, w1: poly(sg, [(a0, w0), (a1, w0), (a1, w1), (a0, w1)])
    ov = P['lp_flange_over']; fl = P['pb_slot'][0] / 2 + ov
    sol = [r(1, -bl, z, bl, top), prism(L, [(-fl, 0), (fl, 0), (fl, top), (-fl, top)], P['pb_slot'][1] + 2 * ov)]
    hk = -t - 0.1; ho, g = A + P['lp_hook'], 0.4
    for sg in (-1, 1):
        ei = half + EAR[0] + (fs if sg < 0 else f); ci = ei - P['lp_clip']
        zb = z - EAR[1] - (P['pb_up'] + P['pb_down'] if sg < 0 else 0.15)      # the button's clip only keeps it from falling out
        sol += [r(sg, bl - 0.5, z, A, z + ft),
                poly(sg, [(A - at - g, z + ft), (A, z + ft), (A, -0.3), (A - at, -0.3), (A - at, z + ft + g)]),
                poly(sg, [(A - 0.1, hk), (ho, hk), (ho, hk - 0.5), (A - 0.1, hk - 4.0)]),
                poly(sg, [(ei, z + 0.1), (ei + ct + g, z + 0.1), (ei + ct + g, z), (ei + ct, z - g), (ei + ct, zb - 1.3), (ei, zb - 1.3)]),
                poly(sg, [(ei + 0.1, zb), (ci, zb), (ci, zb - 0.2), (ei + 0.1, zb - 1.3)])]
    win = [prism(L, [(c - h, z - 1), (c + h, z - 1), (c + h, top + 1), (c - h, top + 1)], P['lp_t'] + 2 * ft_)
           for c, h, ft_ in ((Q['button'], P['pb_w'] / 2 + fs, fs), (Q['led'], P['lp_tooth'] / 2 + f, P['lp_fit_t']))]
    w1 = L['deck']['w'][1]
    for sa in (-1, 1):                                  # bevels past the slot's rounded corners, below the flange
        for sb in (-1, 1):
            c, b, e = Q['v'] + sa * A, Q['u'] + sb * B / 2, 0.3; z0 = w1 + z - 1
            q = [V(b + sb, c + sa, z0), V(b - sb * e, c + sa, z0), V(b - sb * e, c, z0), V(b, c - sa * e, z0), V(b + sb, c - sa * e, z0)]
            win.append(Part.Face(Part.makePolygon([p + V(0, 0, hk - z + 1) for p in q + q[:1]])).extrude(V(0, 0, -hk)))
    return sol[0].fuse(sol[1:]).cut(win).removeSplitter()


def slot(L):
    """cutter for the deck, in T"""
    P, Q = L['P'], L['pb']; ln, wd, r = P['pb_slot']; w0 = L['deck']['w'][0]
    b = Part.makeBox(wd, ln, 10, V(Q['u'] - wd / 2, Q['v'] - ln / 2, w0 - 5))
    return b.makeFillet(r, [e for e in b.Edges if abs(e.Vertexes[0].Point.z - e.Vertexes[-1].Point.z) > 5])


def switch(L, pcb_t):
    """the tact switch, which the board's STEP leaves out (global frame)"""
    P = L['P']; t = L['batt']['t']; x, y = t[0] + P['pb_switch'][1], t[1] - P['pb_switch'][0]; h = P['pb_switch_body'][0] / 2
    b = Part.makeBox(2 * h, 2 * h, P['pb_switch_body'][1] - pcb_t, V(x - h, y - h, t[2] + pcb_t))
    return b.fuse(Part.makeCylinder(P['pb_switch_cap'] / 2, P['pb_switch_top'] - P['pb_switch_body'][1], V(x, y, t[2] + P['pb_switch_body'][1]))).removeSplitter()


def report(L):
    P, Q = L['P'], L['pb']
    return ['', '## Power button and its LED (switch height measured, positions from a photo)', '',
            '- Over the tact switch at board x %.1f, y %.1f and the PLD LED at x %.1f, y %.1f.' % (tuple(P['pb_switch']) + tuple(P['pb_led'])),
            '- Deck slot %.1f x %.1f, corners R%.1f, centred at u %.1f, v %.1f.' % (tuple(P['pb_slot']) + (Q['u'], Q['v'])),
            '- Above the deck: flange %.2f, button %.2f at rest and %.2f pushed (%.2f travel, assumed), LED pipe %.2f. The closed bezel is at 1.49.'
            % (P['pb_flange'], P['pb_top'], P['pb_top'] - P['pb_travel'], P['pb_travel'], P['pb_top'] - P['pb_travel']),
            '- The button can rise %.1f and drop %.1f from its rest before its ear meets the holder.' % (P['pb_up'], P['pb_down']),
            '- `power_pipes.dxf` / `.svg`: both pieces, %.1f mm clear acrylic, drawn %.2f larger all round for the kerf. Cut on the line.' % (P['lp_t'], P['lp_kerf'] / 2),
            '- `power_holder.stl` lies the way it prints; the flange needs support under that side.']
