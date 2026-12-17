"""
make_scanned_parts.py  --  CadQuery models of parts measured from 600 dpi flatbed scans.

  python3 make_scanned_parts.py      (needs: pip install cadquery)

Writes, next to this script:
  switch_board_cys5key.step / .stl    Modos switch board (silkscreen "CYS_5key_004") with its
                                      taped rubber buttons in front, one part
  pi4_case_alu.step                   black finned aluminium Pi 4 case
  cm4_usb_hdmi_adapter.step           Waveshare USB HDMI Adapter (2026-12-17; dimensions in ../parts.py, PARTS['hdmi_ad'])

Measured 2026-12-06 from the scans (600 dpi = 23.62 px/mm; checked against the ruler).
Outline and hole positions are good to about +/-0.2 mm. Heights cannot be seen in a
flatbed scan: every value marked EST is a guess, check it with calipers.
"""
import os
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))

# =============================================================================
# Modos switch board  "CYS_5key_004"  + the taped button set in front of it
# Frame: viewed from the switch side, connector edge at the bottom.
#   origin = bottom-left board corner, +X right, +Y up (away from the connector),
#   Z = 0 at the PCB bottom, switches and buttons point +Z.
# Stack, back to front: PCB | tact switches | button flanges | tape | plate (caps poke
# through the plate holes). The tape holds the buttons in the plate when the board is
# off; it isn't structural. Buttons sit on the switch centres (the plate holes locate
# them; on the loose tape they measured 8.3 pitch vs 8.5 on the board).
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
    # 8-pin 1.25 mm pitch right-angle header, very low profile, opening faces the connector edge
    conn_x0=17.25, conn_w=15.6, conn_d=4.9, conn_h=1.5,  # conn_h EST (low profile)
    # taped buttons (tape 49.1 x 15.6). CRITICAL dimension = cap_d (goes through the plate):
    # edge fit on 15 caps in 3 scans: flat face 4.42 +/-0.06, full cap 4.96 +/-0.06 (edge
    # rounded ~0.3). Plate hole: ~5.3-5.4 for a free fit.
    cap_d=5.0, cap_edge_r=0.3, cap_h=2.5,   # cap_h EST
    tape_hole_d=5.5,                        # grey ring around each cap in the scan
    # caps fitted: the newer Modos board has 4 buttons, so the cap at the long-tape end
    # (over Power, x 8.0) is left off; the tape keeps all 5 holes.
    caps_fitted=(16.5, 25.0, 33.5, 42.0),
    flange_d=7.0, flange_t=1.0,   # flange behind the plate     EST
    tape_t=0.15,                  # EST
    tape_x=(-4.3, 45.5), tape_h=15.6,  # tape runs 12.3 past the first button, 3.5 past the last

)


def switch_board(P=BB):
    w, h, t = P['w'], P['h'], P['t']
    pcb = (cq.Workplane('XY').rect(w, h, centered=False).extrude(t)
           .edges('|Z').fillet(P['corner_r']))
    holes = [(P['hole_dx'], P['hole_dy']), (w - P['hole_dx'], P['hole_dy']),
             (P['hole_dx'], h - P['hole_dy']), (w - P['hole_dx'], h - P['hole_dy'])]
    pcb = pcb.faces('>Z').workplane(origin=(0, 0, t)).pushPoints(holes).hole(P['hole_d'])

    parts = cq.Assembly(name='switch_board_cys5key')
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
    parts.add(sw, name='tact_switches', color=cq.Color(0.75, 0.75, 0.75))

    lw, ll, lh = P['led_size']
    leds = None
    for x in P['led_x']:
        l = cq.Workplane('XY', origin=(x, P['led_y'], t)).rect(lw, ll).extrude(lh)
        leds = l if leds is None else leds.union(l)
    parts.add(leds, name='leds_G_R', color=cq.Color(0.95, 0.95, 0.9))

    conn = (cq.Workplane('XY', origin=(P['conn_x0'], 0, t))
            .rect(P['conn_w'], P['conn_d'], centered=False).extrude(P['conn_h']))
    parts.add(conn, name='connector_8p_1.25', color=cq.Color(0.95, 0.93, 0.85))

    # taped buttons: flange rests on the switch plunger
    zf = t + P['btn_top_h']; zt = zf + P['flange_t']
    caps = None
    for x in P['caps_fitted']:
        c = (cq.Workplane('XY', origin=(x, P['btn_y'], zf)).circle(P['flange_d'] / 2).extrude(P['flange_t'])
             .faces('>Z').workplane().circle(P['cap_d'] / 2).extrude(P['cap_h'])
             .faces('>Z').edges().fillet(P['cap_edge_r']))
        parts.add(c, name='button_%d' % (P['btn_x'].index(x) + 1), color=cq.Color(0.1, 0.1, 0.1))  # 2..5
    x0, x1 = P['tape_x']
    tape = (cq.Workplane('XY', origin=(x0, P['btn_y'] - P['tape_h'] / 2, zt))
            .rect(x1 - x0, P['tape_h'], centered=False).extrude(P['tape_t']))
    tape = tape.cut(cq.Workplane('XY', origin=(0, 0, zt - 0.1))
                    .pushPoints([(x, P['btn_y']) for x in P['btn_x']]).circle(P['tape_hole_d'] / 2).extrude(1))
    parts.add(tape, name='tape', color=cq.Color(0.05, 0.05, 0.05))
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


# =============================================================================
# Waveshare USB HDMI Adapter (comes with the CM4-IO-BASE Acce kit).  Dimensions: PARTS['hdmi_ad'] in ../parts.py.
# Scans: docs/scans/cm4_boards_{bottom,top,ports}.jpg.  No mounting holes.
# =============================================================================
def usb_hdmi_adapter():
    import sys
    sys.path.insert(0, os.path.dirname(HERE))
    from parts import PARTS
    A = PARTS['hdmi_ad']
    def bx(x0, y0, z0, x1, y1, z1):
        return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
    a = cq.Assembly(name='cm4_usb_hdmi_adapter')
    pcb = bx(-A['d'], 0, -A['pcb_t'], 0, A['w'], 0).edges('|Z').fillet(1.2)
    a.add(pcb, name='pcb', color=cq.Color(0.0, 0.25, 0.6))
    for n, (yc, w, z0, z1, out, dep) in A['ports'].items():
        shell = bx(out - dep, yc - w / 2, z0, out, yc + w / 2, z1)
        if n == 'hdmi':      # the two chamfered corners face the PCB
            shell = shell.edges('|X and <Z').chamfer(1.6)
        else:
            shell = shell.edges('|X').fillet(0.6)
        shell = shell.cut(shell.faces('>X').wires().toPending().workplane().offset2D(-0.4).extrude(-8.5, combine=False))
        foot = bx(out - dep, yc - w / 2 + 2, 0, -2.0, yc + w / 2 - 2, z0 + 0.3)
        a.add(shell.union(foot), name=n, color=cq.Color(0.75, 0.72, 0.65))
        for px in ((-1.65,) if n != 'hdmi' else (-3.0, -9.1)):      # shield legs, soldered underneath
            for sg in (-1, 1):
                r = 6.4 if n != 'hdmi' else 7.25
                a.add(bx(px - 1.1, yc + sg * r - 0.75, -A['pcb_t'] - A['pin_h'], px + 1.1, yc + sg * r + 0.75, -A['pcb_t']),
                      name='%s_leg_%d_%d' % (n, round(-px * 10), sg), color=cq.Color(0.8, 0.8, 0.8))
    for n, (yc, w, xb, xm, h) in A['ffc'].items():
        a.add(bx(xm, yc - w / 2, 0, xb, yc + w / 2, h), name=n, color=cq.Color(0.95, 0.93, 0.85))
    return a


if __name__ == '__main__':
    bb = switch_board()
    bb.save(os.path.join(HERE, 'switch_board_cys5key.step'))
    cq.exporters.export(bb.toCompound(), os.path.join(HERE, 'switch_board_cys5key.stl'),
                        tolerance=0.02, angularTolerance=0.1)
    case = pi4_case()
    cq.exporters.export(case, os.path.join(HERE, 'pi4_case_alu.step'))
    usb_hdmi_adapter().save(os.path.join(HERE, 'cm4_usb_hdmi_adapter.step'))
    for n in ('switch_board_cys5key.step', 'switch_board_cys5key.stl', 'pi4_case_alu.step', 'cm4_usb_hdmi_adapter.step'):
        print(n, os.path.getsize(os.path.join(HERE, n)), 'bytes')
