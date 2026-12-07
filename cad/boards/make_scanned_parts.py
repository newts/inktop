"""
make_scanned_parts.py  --  CadQuery models of parts measured from 600 dpi flatbed scans.

  python3 make_scanned_parts.py      (needs: pip install cadquery)

Writes, next to this script:
  modos_buttons_cys5key.step / .stl   Modos button board (silkscreen "CYS_5key_004")
  pi4_case_alu.step                   black finned aluminium Pi 4 case

Measured 2026-12-06 from the scans (600 dpi = 23.62 px/mm; checked against the ruler).
Outline and hole positions are good to about +/-0.2 mm. Heights cannot be seen in a
flatbed scan: every value marked EST is a guess, check it with calipers.
"""
import os
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))

# =============================================================================
# Modos button board  "CYS_5key_004"
# Frame: viewed from the button side, connector edge at the bottom.
#   origin = bottom-left board corner, +X right, +Y up (away from the connector),
#   Z = 0 at the PCB bottom, buttons point +Z.
# =============================================================================
BB = dict(
    w=50.0, h=19.8,          # board outline (scan: 49.98 x 19.79)
    t=1.6,                   # PCB thickness  EST
    corner_r=1.0,            # outline corner radius (small, from scan)
    hole_d=2.3,              # mounting holes (scan ~2.25-2.45; fits M2)
    hole_dx=1.65, hole_dy=1.6,   # hole centre in from the left/right and top/bottom edges
    # buttons: Power, Menu, +, -, Exit
    btn_x=(8.0, 16.5, 25.0, 33.5, 42.0), btn_y=11.45,
    btn_body=5.2, btn_body_h=1.0,     # 5.2 mm SMD tact switch body; height EST
    btn_plunger_d=1.8, btn_top_h=1.5,  # plunger top above the PCB  EST
    btn_lead_w=8.0,                    # lead tip to lead tip in X
    # G / R status LEDs, left of Power
    led_x=(1.75, 3.85), led_y=11.3, led_size=(1.0, 2.0, 0.6),
    # 8-pin 1.25 mm pitch right-angle header, opening faces the bottom (connector) edge
    conn_x0=17.25, conn_w=15.6, conn_d=4.9, conn_h=3.4,  # conn_h EST
)


def button_board(P=BB):
    w, h, t = P['w'], P['h'], P['t']
    pcb = (cq.Workplane('XY').rect(w, h, centered=False).extrude(t)
           .edges('|Z').fillet(P['corner_r']))
    holes = [(P['hole_dx'], P['hole_dy']), (w - P['hole_dx'], P['hole_dy']),
             (P['hole_dx'], h - P['hole_dy']), (w - P['hole_dx'], h - P['hole_dy'])]
    pcb = pcb.faces('>Z').workplane(origin=(0, 0, t)).pushPoints(holes).hole(P['hole_d'])

    parts = cq.Assembly(name='modos_buttons_cys5key')
    parts.add(pcb, name='pcb', color=cq.Color(0.0, 0.5, 0.35))

    sw = None
    for x in P['btn_x']:
        b = (cq.Workplane('XY', origin=(x, P['btn_y'], t))
             .rect(P['btn_body'], P['btn_body']).extrude(P['btn_body_h']))
        b = b.union(cq.Workplane('XY', origin=(x, P['btn_y'], t + P['btn_body_h']))
                    .circle(P['btn_plunger_d'] / 2).extrude(P['btn_top_h'] - P['btn_body_h']))
        for sx in (-1, 1):          # 4 gull-wing leads
            for sy in (-1, 1):
                lx = x + sx * (P['btn_body'] / 2 + (P['btn_lead_w'] - P['btn_body']) / 4)
                ly = P['btn_y'] + sy * 1.85
                b = b.union(cq.Workplane('XY', origin=(lx, ly, t))
                            .rect((P['btn_lead_w'] - P['btn_body']) / 2, 0.7).extrude(0.2))
        sw = b if sw is None else sw.union(b)
    parts.add(sw, name='buttons', color=cq.Color(0.75, 0.75, 0.75))

    lw, ll, lh = P['led_size']
    leds = None
    for x in P['led_x']:
        l = cq.Workplane('XY', origin=(x, P['led_y'], t)).rect(lw, ll).extrude(lh)
        leds = l if leds is None else leds.union(l)
    parts.add(leds, name='leds_G_R', color=cq.Color(0.95, 0.95, 0.9))

    conn = (cq.Workplane('XY', origin=(P['conn_x0'], 0, t))
            .rect(P['conn_w'], P['conn_d'], centered=False).extrude(P['conn_h']))
    parts.add(conn, name='connector_8p_1.25', color=cq.Color(0.95, 0.93, 0.85))
    return parts


# =============================================================================
# Pi 4 aluminium case (two finned halves split horizontally, Pi bolted inside)
# Frame: origin = outer corner at the SD-card end, port side, bottom face.
#   +X along the length toward the USB/Ethernet end, +Y across toward the GPIO side,
#   +Z up (bottom = the face with the 4 screw holes, top = the face with the GPIO slot).
# Fins are not modelled: the block is the outer envelope (fin tips).
# =============================================================================
PC = dict(
    L=89.5, W=58.2, H=25.5,       # scan: 89.5-89.7, 58.2, 25.4-25.7
    corner_r=3.0,                 # plan-view corner radius (from scan)
    split_z=9.65,                 # bottom half thickness (split line on the side scan)
    # Pi 4 board inside: SD edge 3.5 mm in from the case end (ports confirm it to 0.2 mm)
    pi_x0=3.5, pi_y0=(58.2 - 56.0) / 2, pi_pcb_top=6.35, pi_pcb_t=1.4,
    # mounting holes: Pi pattern 58 x 49, screws go in from the bottom face
    hole_d=2.7, hole_depth=15.0,  # clearance for M2.5; blind into the top half (no holes show on top)
    # port-side recess (the flat panel around the ports)
    recess_x=(7.1, 63.5), recess_z=(4.05, 14.65), recess_depth=1.0,  # depth EST
    # GPIO slot through the top (approximate, from the top-face scan)
    gpio_slot=dict(x0=10.0, x1=62.0, yc=53.0, w=7.0),
)


def pi4_case(P=PC):
    L, W, H = P['L'], P['W'], P['H']
    body = (cq.Workplane('XY').rect(L, W, centered=False).extrude(H)
            .edges('|Z').fillet(P['corner_r']).edges('#Z').fillet(0.8))

    # port-side recess
    rx0, rx1 = P['recess_x']; rz0, rz1 = P['recess_z']; rd = P['recess_depth']
    body = body.cut(cq.Workplane('XY').box(rx1 - rx0, rd * 2, rz1 - rz0, centered=False)
                    .translate((rx0, -rd, rz0)))

    def side_slot(xc, zc, lx, dz):        # rounded slot through the port-side wall, long along X
        return (cq.Workplane('XZ').center(xc, zc).slot2D(lx, dz, 0).extrude(-6))

    px = P['pi_x0']; pz = P['pi_pcb_top']
    # Pi 4 port centres from its SD edge: USB-C 11.2, micro-HDMI 26.0 / 39.5, audio 54.0
    # opening sizes from the side scan: USB-C 8.9 x 4.2, micro-HDMI 6.8 x 4.2
    cuts = [side_slot(px + 11.2, pz + 1.6, 9.2, 4.3),     # USB-C
            side_slot(px + 26.0, pz + 1.6, 7.0, 4.3),     # micro-HDMI 0
            side_slot(px + 39.5, pz + 1.6, 7.0, 4.3),     # micro-HDMI 1
            cq.Workplane('XZ').center(px + 54.0, pz + 3.5).circle(3.25).extrude(-6)]  # audio
    for c in cuts:
        body = body.cut(c)

    # USB / Ethernet end openings (Pi 4 drawing, not scanned: that end wasn't in the scans)
    py0 = P['pi_y0']
    for yc, w, h in ((py0 + 9.0, 14.0, 16.5), (py0 + 27.0, 14.0, 16.5), (py0 + 45.75, 16.5, 14.0)):
        body = body.cut(cq.Workplane('XY').box(8, w, h).translate((L, yc, pz + h / 2 - 0.3)))

    # mounting holes from the bottom
    hx = [px + 3.5, px + 61.5]; hy = [py0 + 3.5, py0 + 52.5]
    pts = [(x, y) for x in hx for y in hy]
    body = body.cut(cq.Workplane('XY').pushPoints(pts).circle(P['hole_d'] / 2).extrude(P['hole_depth']))

    # GPIO slot through the top
    g = P['gpio_slot']
    body = body.cut(cq.Workplane('XY', origin=((g['x0'] + g['x1']) / 2, g['yc'], H - 6))
                    .slot2D(g['x1'] - g['x0'], g['w']).extrude(8))

    # split line groove so the two halves read in the model
    z0 = P['split_z'] - 0.15
    outer = cq.Workplane('XY', origin=(-1, -1, z0)).rect(L + 2, W + 2, centered=False).extrude(0.3)
    inner = (cq.Workplane('XY', origin=(0.3, 0.3, z0)).rect(L - 0.6, W - 0.6, centered=False)
             .extrude(0.3).edges('|Z').fillet(P['corner_r'] - 0.3))
    body = body.cut(outer.cut(inner))
    return body


if __name__ == '__main__':
    bb = button_board()
    bb.save(os.path.join(HERE, 'modos_buttons_cys5key.step'))
    cq.exporters.export(bb.toCompound(), os.path.join(HERE, 'modos_buttons_cys5key.stl'),
                        tolerance=0.02, angularTolerance=0.1)
    case = pi4_case()
    cq.exporters.export(case, os.path.join(HERE, 'pi4_case_alu.step'))
    for n in ('modos_buttons_cys5key.step', 'modos_buttons_cys5key.stl', 'pi4_case_alu.step'):
        print(n, os.path.getsize(os.path.join(HERE, n)), 'bytes')
