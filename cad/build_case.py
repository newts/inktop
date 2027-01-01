# -*- coding: utf-8 -*-
"""
build_case.py -- round 3: the Inktop internals inside the USER'S case parts
(source/base_shell.step + source/lid_shell.step), scaled uniformly.

Run inside FreeCAD (GUI via the bridge, or headless):
    import build_case as W; W.run()            # build + export
    freecadcmd -c "import sys; sys.path.insert(0,'.'); import build_case as W; W.run()"

Frames
  global : the user's own coordinates, scaled by s about the origin.
           +X right, +Y toward the hinge (back face at y=0), +Z up.  mm.
  T      : the tilted 'parting' frame.  u = X, v runs up the 6.19 deg parting
           slope, w is normal to it; w = 0 is the base's top (parting) face.
           Keyboard, detour, bezel, panel and lid boards are placed in T.

Everything the user drew is kept; we only ADD bosses/inserts and CUT what the
new parts need (keyboard/detour keep-outs, the lid's rear ledge, the bezel
pocket, the plug hole, Modos USB/buttons/LEDs).  The hinge scales with the
rest (stop angle unchanged, ~111 deg); pin bores are re-drilled at 3.05.
"""
import os, sys, json, math, time, importlib, subprocess

import FreeCAD as App
import Part

V = App.Vector
HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(HERE, 'source')
STEP_DIR = os.path.join(HERE, 'boards')
CACHE = os.path.join(HERE, '.brep_cache')
OUT = os.path.join(HERE, 'out')
# FreeCAD document name, saved as <DOC_NAME>.FCStd. 'inktop' is the round 3 file;
# this branch builds 'inktop_cm4' so a build never overwrites it (round 3 is in git history: 12a8ad9:cad/inktop_pi4_round3.FCStd)
DOC_NAME = 'inktop_cm4'
sys.path.insert(0, HERE)
import bottom_diagram
import color_model
import parts as IL
import power_pipe
from laser2d import write_dxf, write_svg
from stl_binary import write_stl
importlib.reload(IL)
PARTS = IL.PARTS

BASE_FILE = os.path.join(SRC_DIR, 'base_shell.step')
LID_FILE = os.path.join(SRC_DIR, 'lid_shell.step')

# ---------------------------------------------------------------------------
# measured from the user's parts (scale 1, global coords) -- see README round 3
M = dict(
    k=0.1085,            # parting slope dz/dy  (6.19 deg)
    zp0=39.5545,         # base parting face: z = zp0 + k*y
    floor_top=4.0,       # floor top (2.0 inside the hex recesses)
    base_front_in=-176.0, base_back_in=-4.0, base_side_in=(4.0, 246.0),
    shelf=(-15.0, -7.87, 30.0),   # hinge shelf: y0, y1, underside z
    lid_bot=1.27,        # lid bottom face, w above the base parting face
    lid_skin=15.706,     # lid skin underside (centre plateau), w
    lid_wall=(6.92, 243.6),       # lid side-wall inner faces (w 3..8)
    lid_front_in=-172.24,         # lid front inner face at panel level (y)
    lid_ledge=(-29.4, -15.6, 5.3),  # rear ledge inside the lid: y0, y1, top w -> removed
    lid_pocket=(5.4, 244.6, -173.8),  # existing pocket in the lid bottom: x0, x1, y front
    hinge_axis=(-7.0, 40.0), pin_r=1.525,
    # your support ledges (left side; mirrored): x0, x1, y0, y1, top w   (scale 1)
    ledge_side=(4.0, 12.9, -143.4, -93.7, -8.87),     # removed: the deck supports there stand on the floor
    ledge_front=(6.0, 21.8, -173.3, -157.5, -6.49),
    ledge_side_cut=(4.0, 13.2, -143.6, -93.2, 11.8, 20.8),   # box around the side ledges, with your screw hole: x0, x1, y0, y1, z0, z1
    # old features on the right wall (scale 1; x from the outside face): the recess for a port and its round hole, two small blades
    old_recess=(1.36, 4.0, -80.45, -48.85, 12.1, 21.35), old_hole=(-54.1, 19.0, 2.8), old_blades=(4.0, 10.8, -98.25, -94.75, 9.0, 3.0),
    width=250.0,
    # window in the back wall, x and z: the pocket around it, the window, the screws and the round tabs under their heads
    back_panel=dict(rect=(145.0, 5.95, 241.0, 29.95), win=(146.45, 7.4, 239.55, 28.5),
                    screws=((143.8, 11.0), (193.0, 31.2), (242.2, 24.9)), tab_r=3.0, tab_y=-0.6),
)

PARAMS = dict(
    scale=None,          # None = smallest s that fits (rounded up to 0.01)
    lid_clear=1.0,       # keycaps -> lid bottom face (bezel is flush with it)
    cap_extra=4.4,       # caps taller than the modelled 5.5 mm low-profile ones: Cherry R1 ~9.4 (+3.9) + 0.5 margin; 0 = LP caps
    floor_min=2.0,       # floor left under the keyboard pockets
    kb_front_gap=1.5,    # base front inner face -> keyboard plate front
    kb_to_detour=2.0,    # plate back -> detour PCB front (along the slope)
    detour_to_batt=2.0,
    batt_side_gap=1.0, batt_back_gap=0.5, batt_under=9.0, shelf_clear=0.3,
    pi_w=85.0, pi_d=56.0, pi_pcb_t=1.4, pi_top=17.5, pi_standoff=3.0, pi_side_gap=2.5, pi_back_gap=2.5,
    batt_corner=(4.0, 10.0),   # plain support under the battery board's back left corner (no hole there): along the back edge, along the side
    batt_no_post=(0,),         # board holes that get no post: the one by the barrel jack
    plug_hole_d=11.0,
    bezel_t=1.5,         # steel (FR4 alternative: 1.6)
    bezel_screw='M2.5',  # same screw as the deck: plain holes, the head sits on the steel
    panel_gap=0.6, fpc_bend=4.0, bezel_win_margin=1.0,
    modos_cutouts=False,       # lid openings for the Modos USB-C, buttons and LEDs: closed while the board looks for a new place (HANDOFF.md)
    modos_gap_below=2.5, usb_cut=(12.0, 7.0), btn_cut_margin=2.5,
    # insert pockets (d, depth): STILL THE OLD STRAIGHT POCKETS.  The McMaster inserts (94180A321 / 94180A307) are tapered;
    # the final sizes wait for the insert test block.  Catalogue: M2.5 d 3.86 x >= 4.4, M2 d 3.0 x >= 3.9, 8 deg taper.
    insert_m25=(3.6, 4.5), insert_m2=(3.2, 3.5), relief_m25=2.7, relief_m2=2.3, relief_depth=4.0,
    lid_skin_min=1.5,          # lid left over the relief holes
    squeeze=10.5,        # mm taken out of the width (round 3 fit-tested); None = squeeze_frac of the most that fits
    squeeze_frac=0.5,
    squeeze_x=(36.0, 214.0),   # (scale-1 x) only the part between these is narrowed; ends stay exact
    deck_t=1.5,          # lower deck sheet, steel (FR4 alternative: 1.6 -- top stays flush, bottom moves)
    deck_top_w=0.0,      # deck top face = base parting face
    deck_clear=0.3,      # deck edge -> inner walls
    deck_key_margin=0.8, # deck openings around keycaps
    deck_post_od=7.0,
    batt_post_right=18.14,     # the post right of the battery board: how far from the board
    cable_5v_up=7.5,           # the 5 V cable's keep-out: its bottom, above the floor
    detour_props=((-96.0, -13.0), (-61.0, -13.0), (-6.0, -13.0), (29.0, -13.0), (48.1, -13.0), (67.2, -13.0), (86.3, -13.0), (102.5, -13.0),
                  (-66.0, 8.9), (10.0, 8.9), (67.2, 8.9), (102.5, 8.9)),   # plain posts under the detour PCB (board x, y): front edge, back edge
    detour_prop_od=4.0, detour_prop_gap=0.1,
    batt_post_fwd=2.0,         # the post right of the battery board, this much further forward: clear of its 5 V plug (KEEPOUT_5v)
    kb_plate_mounts='middle',  # which plate holes get standoffs: 'inner' | 'middle' | 'outer' | 'all' | [indices 0..11]
    kb_standoffs=(6, 12),      # keyboard plate standoffs: front row, back row (McMaster 95947A001 / A007)
    standoff_af=4.5, plate_boss_od=6.5, plate_boss_min=1.0,
    standoff_seat_d=5.6,       # floor pocket around a standoff that sits below the floor surface (4.5 AF = 5.2 corners)
    # M2.5 x 5 flat head, 90 deg (92703A157, ISO 14581: head d 4.7, k 1.5 -> cone 5.5 at the head's top face)
    fh_len=5.0, fh_cone_d=5.5, fh_k=1.5, fh_bore_d=5.2,
    kb_screw_engage=2.5,       # thread of the floor screw in the standoff (front row: whatever a flush head gives)
    kb_screw_sink=0.25,        # head top inside the bottom face (the axis is tilted 6.2 deg)
    keep_pin_d=3.05,     # re-drill the scaled pin bores to this (None = leave scaled)
    lid_angle=0.0,       # view only
    host='cm4',          # 'pi4' = round 3 Pi 4 placeholder on floor bosses | 'cm4' = Waveshare CM4-IO-BASE-A on posts from the floor
    # ---- CM4 carrier (host='cm4'); board numbers in parts.PARTS['cm4']
    cm4_remove_jacks=True,     # RJ45 (RJ1) + USB-A stack (USB_HOST-2) desoldered: left out of the model and the clash check
    cm4_m2=None,               # None | '2230' | '2242': M.2 SSD on the bottom side, in the clash check
    m2_h=6.7,                  # M.2 envelope below the PCB bottom: the socket is 91302-..-067 (6.7 mm), the card sits inside that
    heatsink=(53.0, 40.0, None),   # copper heatsink (L along board x, W along board y, h), centred on the CM4.
                               #   h=None: as tall as the stack allows (to be machined/found to suit)
    heatsink_off=(1.0, 0.0),   # its centre offset from the CM4 centre (board x, y): 1 mm clear of the fan header
    pad_t=1.5, pad_compress=0.3,   # gap pad between the heatsink and the deck (compressed by pad_compress)
    header_clear=1.0,          # 40-pin header top -> deck underside (the header stays on)
    cm4_hole_edge=5.0,         # back carrier holes -> deck back edge (sets where the carrier sits)
    cm4_post_od=6.5,           # floor posts under the carrier's 4 holes: 0.4 clear of the 40-pin header's legs at the top
    cm4_foot_od=9.0, cm4_foot_drop=8.0,   # thicker below that (from cm4_foot_drop under the board down)
    ffc_gap=11.0,              # carrier +X edge -> adapter inner edge (room for the FFC slack, bends at ffc_r)
    ffc_insert=4.0,            # FFC length inside each connector; EST
    ffc_len=60.0, ffc_r=3.0,   # the kit's cables (contacts on opposite sides at the two ends); bend radius of the slack loop
    ffc_ko=1.0,                # kept free on each side of the cable
    usbc_plug_ko=15.0,         # free length left of the carrier's USB-C for a (right-angle) plug
    # ---- right-side deck flange for the adapter (ONE bend: deck_t steel, flat brake)
    flange_h=None,             # deck top -> flange bottom; None = 2 x deck_t below the lowest port cutout
    bend_r=None,               # inside bend radius; None = deck_t
    k_factor=0.44,
    flange_inset=0.2,          # flange outer face, in from the wall's outer face
    flange_end_gap=3.0,        # adapter end -> flange end (along the wall)
    slot_clear=0.5,            # wall opening around the flange, each side (bend tolerance)
    port_cut_clear=0.4,        # flange cutouts around the port shells
    ad_drop=15.0,              # deck underside -> adapter PCB top.  The board has NO mounting holes: it clips into a platform
                               #   on the case floor (adapter_platform).  12 put the placeholder into the right wall; min. is in the report.
    plat_fit=0.15,             # play around the PCB at the hooks and the inner-edge stops
    plat_wall=1.6, plat_stop=2.5,   # platform walls; stop thickness behind the inner edge
    plat_hook_t=1.4, plat_hook_lip=1.2,   # hook arm thickness, lip over the PCB (0.8 was a bit small in the print)
    plat_hook_x=(-23.0, -11.0),           # the arms, from the port edge
    side_screw_in=5.1,         # side-wall deck screws: in from the wall (was 3.6)
    front_screw_in=7.8,       # front-corner deck screws: in from the side wall: clear of the deck's chamfered corners, and the ledge under it is solid
    # ---- light pipe for the battery board's level LEDs: slot in the deck, printed holder that snaps into it, laser-cut acrylic comb.
    # LEDs measured from the user's photo (docs/scans/battery_board_leds.webp), scaled on the board's mounting holes: about +-0.5 mm.
    lp=True,
    lp_led=(66.5, 104.5),      # middle of the LED row on the battery board (board x, y); the row runs along board x
    lp_n=4, lp_pitch=4.1,      # number of LEDs, spacing
    lp_led_gap=1.5,            # battery PCB top -> foot of the comb (LED about 0.8 high + air)
    lp_t=3.0,                  # acrylic sheet
    lp_tooth=2.5, lp_fit=0.1,  # tooth width; play around the teeth and in the deck slot, each side
    lp_foot=3.3,               # tooth width below the links, over the LEDs: room for a mismatch along the row
    lp_fit_t=0.1,              # play across the sheet, each side: 3.2 takes 3 mm and (just) 1/8 in sheet
    lp_kerf=0.16,              # laser kerf in the acrylic: the comb's DXF and SVG are drawn half of this larger all round
    lp_slot=(22.0, 7.0, 0.5),  # deck slot: along the row, across, corner radius
    lp_flange=0.8, lp_flange_over=1.5,   # holder's flange on top of the deck (the bezel closes 1.49 above it); how far it covers past the slot
    lp_dome=0.35,              # the teeth's rounded tops: how far their middle stands above the flange
    lp_hook=1.3, lp_clip=1.2,  # how far the hooks reach out (under the deck) and the clips in (under the comb's ears)
    # ---- power button + LED pipe over the battery board's tact switch (power_pipe.py); sheet, fits, hooks and clips as the light pipe's
    # positions from docs/scans/battery_board_switch.jpg, scaled on the mounting hole and the board's edges: about +-0.3 mm
    pb=True,
    pb_switch=(67.4, 5.6), pb_led=(62.0, 6.8),   # switch and PLD LED on the battery board (board x, y)
    pb_switch_top=7.0, pb_switch_body=(6.0, 5.5), pb_switch_cap=3.7,   # measured from the PCB's bottom: cap top; body (width, its top); cap diameter
    pb_travel=0.25,            # how far the switch goes in: assumed, typical of this size
    pb_top=1.15, pb_dome=0.3,  # button's middle above the deck at rest (closed bezel 1.49); how much its rounded top rises
    pb_w=5.0, pb_slide=0.2,    # button's width along the row; play around it, each side
    pb_up=0.2, pb_down=0.8,    # how far it can rise / drop from its rest before the holder stops it
    pb_flange=0.6, pb_slot=(16.4, 7.0, 0.5),     # holder's flange above the deck; deck slot: along the row, across, corner radius
    # ---- back panel over the window in the back wall: a flat sheet on the three screw tabs (0.7 inside the back face)
    bp_t=1.5, bp_fit=0.25,     # steel sheet (the deck's), play to the pocket's edge
    bp_hole=2.7,               # screw holes; the case's own are 2.34 (2.22 across), plastic, no inserts
    bp_hex=(7.0, 1.6),         # grille: hexagon across the flats, steel left between two
    ad_edge_gap=0.15,          # adapter PCB port edge -> flange inner face (HDMI shell then ends flush with the flange)
)


# ---------------------------------------------------------------------------
def auto_scale(P):
    """smallest uniform scale that fits -- each line is one constraint"""
    k = M['k']; ca = math.cos(math.atan(k))
    kb, dt = PARTS['kb'], PARTS['detour']
    c = {}
    # lid: panel + FPC fold between the lid front face and the (cut) rear ledge
    need = PARTS['panel']['short'] + P['fpc_bend'] + P['panel_gap']
    c['lid depth (panel)'] = need / ((M['lid_ledge'][1] - M['lid_front_in']) / ca)
    # base: keyboard + detour (on the slope) + battery between the front and back inner faces
    need = (P['kb_front_gap'] + (2 * kb['plate_half_d'] + P['kb_to_detour'] + (dt['ymax'] - dt['ymin'])) * ca
            + P['detour_to_batt'] + PARTS['batt']['w'] + P['batt_back_gap'])
    c['base depth'] = need / (M['base_back_in'] - M['base_front_in'])
    # battery cells under the hinge shelf: floor*s + under + 21 + clear <= shelf*s
    c['battery under hinge shelf'] = (P['batt_under'] + PARTS['batt']['top'] + P['shelf_clear']) / (M['shelf'][2] - M['floor_top'])
    return c


class Frame:
    """tilted parting frame T at scale s"""
    def __init__(self, s):
        self.s = s
        self.a = math.atan(M['k'])
        self.pl = App.Placement(V(0, 0, M['zp0'] * s), App.Rotation(V(1, 0, 0), math.degrees(self.a)))
        self.inv = self.pl.inverse()

    def g(self, u, v, w):
        return self.pl.multVec(V(u, v, w))

    def l(self, x, y, z):
        return self.inv.multVec(V(x, y, z))

    def v_at(self, y, w):            # local v of a point with global y at height w
        return (y + w * math.sin(self.a)) / math.cos(self.a)

    def place(self, t, rot=None):
        return self.pl.multiply(App.Placement(V(*t), rot or App.Rotation()))

    def shape(self, shp):
        s = shp.copy(); s.transformShape(self.pl.toMatrix()); return s


# ---------------------------------------------------------------------------
def compute(meas=None, **over):
    P = dict(PARAMS); P.update(over)
    cons = auto_scale(P)
    s = P['scale'] or math.ceil(max(cons.values()) * 100 - 1e-9) / 100
    T = Frame(s)
    k = M['k']; sa, ca = math.sin(T.a), math.cos(T.a)
    kb, bt, dt, pn, mb, ad = (PARTS[n] for n in ('kb', 'batt', 'detour', 'panel', 'mb', 'adapter'))
    L = dict(P=P, s=s, T=T, cons=cons, notes=[])
    floor = M['floor_top'] * s
    yf, yb = M['base_front_in'] * s, M['base_back_in'] * s
    meas = meas or {}
    D = meas.get('squeeze', P['squeeze'] or 0.0)
    xa, xb = P['squeeze_x'][0] * s, P['squeeze_x'][1] * s
    fmid = (xb - xa - D) / (xb - xa)
    X = lambda x: x if x <= xa else (x - D if x >= xb else xa + (x - xa) * fmid)
    L.update(squeeze=D, fx=X, squeeze_f=fmid)
    xl, xr = X(M['base_side_in'][0] * s), X(M['base_side_in'][1] * s)
    cx = (M['width'] * s - D) / 2
    lidbot = M['lid_bot'] * s
    L.update(floor=floor, yf=yf, yb=yb, cx=cx, lidbot=lidbot, width=M['width'] * s - D, xl=xl, xr=xr)

    # ---- keyboard: tilted with the parting face, caps lid_clear under the lid bottom
    w_kb = lidbot - P['lid_clear'] - kb['cap_top'] - P['cap_extra']
    v_pf = T.v_at(yf + P['kb_front_gap'], w_kb + kb['plate_bot'])
    v_kc = v_pf + kb['plate_half_d']
    L['kb'] = dict(t=(cx, v_kc, w_kb))
    L['kb_w'] = w_kb
    pf = T.g(cx, v_kc - kb['pcb_edge'], w_kb)
    L['kb_front_floor_gap'] = pf.z - floor           # switch pins hang 1.5
    bc = kb['boxes']['bottom_components']
    L['kb_comp_floor_gap'] = T.g(cx, v_kc + bc[1], w_kb + bc[2]).z - floor
    L['kb_pocket'] = max(0.0, 2.0 - L['kb_front_floor_gap'], 0.5 - L['kb_comp_floor_gap'])   # floor pocket depth needed
    if floor - L['kb_pocket'] < P['floor_min'] - 1e-6:
        L['notes'].append('keyboard needs a %.2f mm floor pocket: leaves less than floor_min' % L['kb_pocket'])
    L['kb_ears'] = [(cx + x, v_kc + y) for x, y in kb['pcb_notch_holes']]

    # ---- detour: same tilted plane (keys level with the keyboard), behind it
    w_dt = lidbot - P['lid_clear'] - dt['cap_top'] - P['cap_extra']
    v_dc = v_kc + kb['plate_half_d'] + P['kb_to_detour'] - dt['ymin']
    L['detour'] = dict(t=(cx, v_dc, w_dt))
    L['detour_holes'] = [(cx + x, v_dc + y) for x, y in dt['holes']]
    det_back_y = T.g(cx, v_dc + dt['ymax'], w_dt).y

    # ---- battery (flat, back-left, barrel jack at the back wall)
    batt_back = yb - P['batt_back_gap']
    bx0 = xl + P['batt_side_gap']
    bz = floor + P['batt_under']
    L['batt'] = dict(t=(bx0, batt_back, bz), rz=-90.0)
    L['batt_front'] = batt_back - bt['w']
    L['batt_right'] = bx0 + bt['d']
    L['batt_top'] = bz + bt['top']
    L['detour_batt_gap'] = L['batt_front'] - det_back_y
    L['shelf_gap'] = M['shelf'][2] * s - L['batt_top']
    by_, bzz = bt['barrel_axis']
    L['plug'] = dict(x=bx0 + by_, z=bz + bzz)

    # ---- Pi placeholder (back-right)
    px0 = xr - P['pi_side_gap'] - P['pi_w']
    py0 = yb - P['pi_back_gap'] - P['pi_d']
    pz = floor + P['pi_standoff']
    L['pi_box'] = (px0, py0, pz, px0 + P['pi_w'], py0 + P['pi_d'], pz + P['pi_top'])
    L['pi_holes'] = [(px0 + 3.5, py0 + 3.5), (px0 + 61.5, py0 + 3.5), (px0 + 3.5, py0 + 52.5), (px0 + 61.5, py0 + 52.5)]
    if P['host'] == 'cm4':          # carrier under the deck at the right wall
        cm4_layout(L, P, T)

    # ---- lid: bezel flush with the lid bottom, panel on it, FPC edge toward the hinge
    bzt = P['bezel_t']
    w_bez = (lidbot, lidbot + bzt)
    w_pan = lidbot + bzt + pn['front']               # panel back face level (Z0 of round 2)
    v_front = T.v_at(M['lid_front_in'] * s, w_pan)
    v_beak = T.v_at(M['lid_ledge'][1] * s, w_pan)
    Y0 = v_beak - P['fpc_bend']
    Xc = cx + pn['long'] / 2
    L['panel'] = dict(t=(Xc, Y0, w_pan))
    L['panel_front_gap'] = (Y0 - pn['short']) - v_front
    a = pn['active']; m = P['bezel_win_margin']
    L['window'] = (Xc - a[3] - m, Y0 - a[2] - m, Xc - a[1] + m, Y0 - a[0] + m)
    L['panel_rect'] = (Xc - pn['long'], Y0 - pn['short'], Xc, Y0)
    L['bezel'] = dict(rect=(X(M['lid_pocket'][0] * s) + 0.3, T.v_at(M['lid_pocket'][2] * s, lidbot) + 0.3,
                            X(M['lid_pocket'][1] * s) - 0.3, v_beak - 0.3), w=w_bez)
    board_bot = w_pan + P['modos_gap_below']
    wall_r = meas.get('lid_wall_r_at_mb', X(M['lid_wall'][1] * s))
    mbx0 = wall_r - 0.3 - mb['right']
    mby0 = (Y0 - pn['short'] / 2) - 36.5
    L['mb'] = dict(t=(mbx0, mby0, board_bot))
    L['mb_holes'] = [(mbx0 + x, mby0 + y) for x, y in mb['holes']]
    L['mb_box'] = (mbx0 - 3.5, mby0 - 3.5, board_bot, mbx0 + mb['right'], mby0 + 76.5, board_bot + mb['top'])
    L['mb_pcb_top'] = board_bot + mb['t']
    u = mb['usb']; uy, uz = P['usb_cut']
    L['usb_cut'] = (mby0 + (u[1] + u[4]) / 2 - uy / 2, board_bot + (u[2] + u[5]) / 2 - uz / 2,
                    mby0 + (u[1] + u[4]) / 2 + uy / 2, board_bot + (u[2] + u[5]) / 2 + uz / 2)   # (v0,w0,v1,w1)
    bm = P['btn_cut_margin']; bb = mb['buttons']
    L['btn_cut'] = (mbx0 + bb[0] + 0.5, mby0 + bb[1] - bm, wall_r + 20, mby0 + bb[3] + bm)
    lb_ = mb['boxes']['leds']
    L['led_cut'] = (mbx0 + lb_[0] - 0.6, mby0 + lb_[1] - 0.6, mbx0 + lb_[3] + 0.6, mby0 + lb_[4] + 0.6)
    adx = mbx0 - 3.5 - 8.0 - 59.0 / 2 - 170.5
    ady = (Y0 - 45.0) + 73.45
    L['adapter'] = dict(t=(adx, ady, board_bot + ad['bottom']))
    x0, y0, _, x1, y1, _ = ad['boxes']['pcb']
    L['adapter_rect'] = (adx + x0, ady + y0, adx + x1, ady + y1)
    L['board_bot'] = board_bot
    L['lid_need_w'] = max(board_bot + mb['top'], board_bot + ad['bottom'] + ad['top'])

    # lid bosses (local u, v); heights found by ray in build()
    pr = L['panel_rect']
    lw = X(M['lid_wall'][0] * s)
    bxl = (lw + pr[0]) / 2
    bxr = (X(M['lid_wall'][1] * s) + pr[2]) / 2
    ys = (pr[1] + 12, (pr[1] + pr[3]) / 2, pr[3] - 12)
    L['bezel_screws'] = [(x, y) for x in (bxl, bxr) for y in ys
                         if not (x == bxr and L['mb_box'][1] - 5 < y < L['mb_box'][4] + 5)]
    L['panel_pads'] = [(pr[0] + 10, pr[1] + 10), (pr[2] - 10, pr[1] + 10), (pr[0] + 10, pr[3] - 14),
                       ((pr[0] + pr[2]) / 2 - 40, pr[1] + 10), ((pr[0] + pr[2]) / 2 - 40, pr[3] - 14)]
    ar = L['adapter_rect']
    L['adapter_guides'] = [(ar[0] - 1.5, ar[1] - 1.5), (ar[2] + 1.5, ar[1] - 1.5), (ar[0] - 1.5, ar[3] + 1.5), (ar[2] + 1.5, ar[3] + 1.5)]

    # base bosses: flat ones (global x,y) and tilted ones (local u,v)
    bosses = []
    hdr = bt['boxes']['header_2x9']
    for i_, (hx, hy) in enumerate(bt['holes']):
        if i_ in P['batt_no_post']:
            continue
        x, y = bx0 + hy, batt_back - hx
        b = dict(kind='batt', x=x, y=y, z1=bz, od=6.0, thread='M2.5')
        if hdr[1] - 0.5 < hy < hdr[4] + 0.5 and hx < hdr[0] < hx + 3.0:
            b['clip_ymin'] = batt_back - (hdr[0] - 0.2)
        bosses.append(b)
    for (x, y) in (L['pi_holes'] if P['host'] == 'pi4' else ()):
        bosses.append(dict(kind='pi', x=x, y=y, z1=pz, od=6.0, thread='M2.5'))
    L['bosses'] = bosses
    bcx, bcy = P['batt_corner']        # (x0, y0, x1, y1), grown into both walls
    L['batt_corner'] = (xl - 0.5, batt_back - bcy, bx0 + bcx, yb + 0.5)
    L['detour_props'] = [(cx + x, v_dc + y) for x, y in P['detour_props']]
    L['tilt_bosses'] = [dict(kind='detour', u=u_, v=v_, w1=w_dt, od=5.0, thread='M2') for u_, v_ in L['detour_holes']]

    # ---- keyboard PLATE mount: printed boss + stock F-F standoff at every plate hole,
    #      screw down through the plate, screw up through the floor
    sel = P['kb_plate_mounts']
    groups = {'inner': (37.6,), 'middle': (53.0,), 'outer': (66.8,), 'all': (37.6, 53.0, 66.8)}
    mounts = []
    w_pb = w_kb + kb['plate_bot']
    ca_ = math.cos(T.a)
    for i, (hx, hy) in enumerate(kb['plate_holes']):
        u_, v_ = cx + hx, v_kc + hy
        pz = T.g(u_, v_, w_pb).z
        # floor surface under the hole: the floor top, or the keyboard pocket where it dips below it
        pocket_z = max(P['floor_min'], T.g(u_, v_, w_kb - 2.0).z)
        fz = min(floor, pocket_z)
        h = (pz - fz) / ca_
        Lst = P['kb_standoffs'][0 if hy < 0 else 1]
        if isinstance(sel, (list, tuple)):
            pop = i in sel
        else:
            pop = any(abs(abs(hx) - x) < 0.1 for x in groups[sel])
        # floor screw (flat head, from below): its top face at w_head, never proud of the bottom face (z = 0)
        w_top = w_pb - Lst
        w_exit = (-T.pl.Base.z - v_ * math.sin(T.a)) / math.cos(T.a)
        w_head = max(w_exit + P['kb_screw_sink'], w_top - (P['fh_len'] - P['kb_screw_engage']))
        mounts.append(dict(i=i, u=u_, v=v_, h=h, L=Lst, w_top=w_top, populated=pop, w_exit=w_exit, w_head=w_head,
                           engage=P['fh_len'] - (w_top - w_head), land=w_top - w_head - P['fh_k'], boss=h - Lst))
    L['plate_mounts'] = mounts
    L['tilt_bosses'] += [dict(kind='prop', u=u_, v=v_, w1=w_dt - P['detour_prop_gap'], od=P['detour_prop_od'], thread=None) for u_, v_ in L['detour_props']]
    for m in mounts:
        L['tilt_bosses'].append(dict(kind='kbplate', u=m['u'], v=m['v'], w1=m['w_top'], od=P['plate_boss_od'],
                                     thread=None, bottom_screw=True, w_head=m['w_head'], seat=m['boss'] < 0))

    # ---- lower deck: flat sheet in T, top flush with the parting face
    dt_w1 = P['deck_top_w']; dt_w0 = dt_w1 - P['deck_t']
    km, dkb = P['deck_key_margin'], dt['boxes']
    kk = kb['boxes']['keycaps']
    holes = [(cx + kk[0] - km, v_kc + kk[1] - km, cx + kk[3] + km, v_kc + kk[4] + km)]
    dk = dkb['keycaps']
    holes.append((cx + dk[0] - km, v_dc + dk[1] - km, cx + dk[3] + km, v_dc + dk[4] + km))
    e = dkb['encoder']; ecx, ecy = (e[0] + e[3]) / 2, (e[1] + e[4]) / 2     # keyswitch where the EC11 was
    L['detour_extra_key'] = (cx + ecx, v_dc + ecy)
    holes.append((cx + ecx - 9 - km, v_dc + ecy - 9 - km, cx + ecx + 9 + km, v_dc + ecy + 9 + km))
    o = dkb['oled']
    holes.append((cx + o[0] - 0.5, v_dc + o[1] - 0.5, cx + o[3] + 0.5, v_dc + o[4] + 0.5))
    L['deck'] = dict(w=(dt_w0, dt_w1), holes=holes,
                     v_front=T.v_at(yf, dt_w0), v_back=T.v_at(M['shelf'][0] * s - 2.0, dt_w0))
    # deck support: tilted posts from the floor + two tabs on the side walls over battery / Pi
    dpu_l = (xl + cx - 105.1) / 2; dpu_r = 2 * cx - dpu_l
    posts = []
    yb_row = yb - 30.0
    posts.append((L['batt_right'] + P['batt_post_right'], T.v_at(yb_row - (P['batt_post_fwd'] if P['host'] == 'cm4' else 0.0), dt_w0)))
    if P['host'] == 'cm4':           # the carrier takes the Pi's post spot: a post in front of it instead
        posts.append(L['cm4']['post'])
    else:
        posts.append((px0 - 8.0, T.v_at(yb_row, dt_w0)))
    L['deck_posts'] = posts
    L['tilt_bosses'] += [dict(kind='deck', u=u_, v=v_, w1=dt_w0, od=P['deck_post_od'], thread='M2.5') for u_, v_ in posts]
    if P['host'] == 'cm4':           # the carrier's own posts: it is screwed down into them before the deck goes on
        L['tilt_bosses'] += [dict(kind='cm4', u=u_, v=v_, w1=L['cm4']['w_post'], od=P['cm4_post_od'], thread='M2.5',
                                  foot=(P['cm4_foot_od'], P['cm4_foot_drop'])) for u_, v_ in L['cm4']['holes']]
    # columns on the walls up to the deck: (u_wall, sign, v0, v1, w_bottom, inner_u_extent); w0 None = they stand on the floor
    ribs = []
    ls, lf = M['ledge_side'], M['ledge_front']
    for (lx0, lx1, ly0, ly1, lw), fr, hi in ((ls, 0.25, None), (lf, 0.5, P['front_screw_in'])):
        vc = T.v_at((ly0 + (ly1 - ly0) * fr) * s, lw * s - 0.3)
        ribs.append(dict(u=xl, sg=+1, v=vc, w0=None, ext=X(lx1 * s) - xl, hole_in=hi, corner=hi is not None))
        ribs.append(dict(u=xr, sg=-1, v=vc, w0=None, ext=xr - X((M['width'] - lx1) * s), hole_in=hi, corner=hi is not None))
    for sg, xw in ((+1, xl), (-1, xr)):      # beside the detour
        ribs.append(dict(u=xw, sg=sg, v=v_dc, w0=None, ext=min(10.0, (cx - 105.1 - xl) - 3.0)))
    for sg, xw in ((+1, xl), (-1, xr)):      # over the battery / Pi near the back: the board is under it, so a 45 deg gusset instead
        ribs.append(dict(u=xw, sg=sg, v=T.v_at(yb - 28.0, dt_w0), w0=dt_w0 - 6.0, ext=P['side_screw_in'] + 3.5, gusset=sg > 0))
    if P['host'] == 'cm4':           # the flange's wall opening replaces the right-wall supports along it
        tv0, tv1 = L['cm4']['tab_v']
        ribs = [r_ for r_ in ribs if not (r_['sg'] < 0 and tv0 - 6 < r_['v'] < tv1 + 6)]
    L['deck_ribs'] = ribs
    cf = PARTS['batt']['boxes']['cells']
    L['deck_batt_gap'] = (T.g(0, T.v_at(batt_back - cf[3], dt_w0), dt_w0).z - L['batt_top'])
    L['caps_above_deck'] = (w_kb + kb['cap_top'] + P['cap_extra']) - dt_w1

    if P['lp']:
        lightpipe_layout(L, P, T)
    if P['pb']:
        power_pipe.layout(L, P, T, M['zp0'] * L['s'], PARTS['batt']['boxes']['pcb'][5])

    # overall
    L['size'] = (M['width'] * s - D, 182.0 * s)
    L['closed_front'] = 27.0 * s
    L['closed_back'] = 52.37 * s
    return L


def cm4_layout(L, P, T):
    """CM4-IO-BASE-A on floor posts under the deck (components up), the USB HDMI Adapter on a one-bend right-side
    deck flange.  All in T (u = x, v up the slope, w normal to it).  Fills L['cm4']."""
    C = PARTS['cm4']; b = C['boxes']; s = L['s']; Q = {}
    t = P['deck_t']; r = P['bend_r'] or t
    dw1 = P['deck_top_w']; dw0 = dw1 - t
    v_back = T.v_at(M['shelf'][0] * s - 2.0, dw0)
    # stack: deck underside -> pad -> heatsink -> CM4 -> DF40 stack -> PCB top
    pad_c = P['pad_t'] - P['pad_compress']
    cm_top = C['cm4_stack'] + C['cm4_t']
    hl, hw_, hh = P['heatsink']
    hdr = b['header_40p'][5]
    gap = max(hdr + P['header_clear'], cm_top + pad_c + (hh if hh else 0.5))      # PCB top -> deck underside
    hh = hh if hh else gap - cm_top - pad_c
    Q.update(gap=gap, hs=(hl, hw_, hh), pad_built=gap - cm_top - hh, w_pcb=dw0 - gap, header_gap=gap - hdr)
    w_pcb = Q['w_pcb']
    # u: flange outer face at the wall, adapter inside it, carrier left of that
    uo = L['width'] - P['flange_inset']
    ad = PARTS['hdmi_ad']
    u_ao = uo - t - P['ad_edge_gap']; u_ai = u_ao - ad['d']
    u0 = u_ai - P['ffc_gap'] - b['pcb'][3]
    v0 = v_back - P['cm4_hole_edge'] - max(y for _, y in C['holes'])
    Q.update(t=(u0, v0, w_pcb), uo=uo, u_ao=u_ao, u_ai=u_ai, v_back=v_back,
             usbc_left=u0 + C['dwg_boxes']['usb_c'][0],
             holes=[(u0 + x, v0 + y) for x, y in C['holes']], w_post=w_pcb - C['pcb_t'])
    # adapter along the wall
    v_af = v0; v_ab = v_af + ad['w']       # in line with the carrier: the FFC connectors then face each other
    Q['tab_v'] = (v_af - P['flange_end_gap'], v_back)
    # heights: cutouts >= 2 t below the flange-side bend tangent
    w_bt = dw0 - r
    cc = P['port_cut_clear']
    ph = max(p_[3] for p_ in ad['ports'].values())
    need_ad = dw0 - (w_bt - 2 * t - cc - ph)
    Lad = P['ad_drop']
    if Lad < need_ad - 1e-6:
        L['notes'].append('ad_drop %.1f: the port cutouts come within 2 x deck_t of the bend (needs %.1f)' % (Lad, need_ad))
    pt = dw0 - Lad
    cuts = [(v_af + wc - pw / 2 - cc, pt + z0_ - cc, v_af + wc + pw / 2 + cc, pt + z1_ + cc) for wc, pw, z0_, z1_, _o, _d in ad['ports'].values()]
    cut_bot = min(c_[1] for c_ in cuts)
    w_fb = (dw1 - P['flange_h']) if P['flange_h'] else cut_bot - 2 * t
    if w_fb > cut_bot - t:
        L['notes'].append('flange_h leaves less than deck_t under the port cutouts')
    BA = math.pi / 2 * (r + P['k_factor'] * t)
    Q.update(ad_drop=Lad, ad_drop_min=need_ad, ad_pcb_top=pt, ad_v=(v_af, v_ab), cuts=cuts, w_fb=w_fb, w_bt=w_bt, r=r, BA=BA,
             u_c=uo - t - r, flange_h=dw1 - w_fb, flange_flat=w_bt - w_fb,
             cut_to_bend=w_bt - max(c_[3] for c_ in cuts))
    # FFC runs: carrier bottom-side connector at its +X edge -> adapter connector (top side, inner edge)
    ffc = {}
    for name, ex, key in (('HDMI1 20-pin 0.5', 'hdmi1', 'ffc20'), ('USB 6-pin 1.0', 'usb6', 'ffc6')):
        x, y = C['ffc_exit'][ex]
        a = V(u0 + x, v0 + y, w_pcb - C['pcb_t'] - 1.2)
        f = ad['ffc'][key]
        bpt = V(u_ao + f[3], v_af + f[0], pt + f[4] / 2)
        d = bpt - a
        ffc[name] = dict(a=a, b=bpt, run=abs(d.x) + abs(d.z), side=d.y, need=abs(d.x) + abs(d.z) + 2 * P['ffc_insert'])
        ffc[name].update(ffc_path(P, a, bpt, f[0], {'hdmi1': 10.5, 'usb6': 7.0}[ex]))
        if not ffc[name]['ok']:
            L['notes'].append('FFC %s: the slack does not fit the loop, change ffc_gap' % name)
    Q['ffc'] = ffc
    # deck post in front of the carrier (between it and the detour)
    dc = L['detour']['t']
    v_det = dc[1] + PARTS['detour']['ymax']
    Q['post'] = (u0 - 34.0, (v0 + v_det) / 2)
    Q['post_room'] = v0 - v_det
    L['cm4'] = Q
    return Q


def ffc_path(P, a, b, yc, width):
    """the cable between the two mouths a (carrier) and b (adapter), in the u-w plane: out of the carrier, half a turn
    down and back under its connector, half a turn, out again and up into the adapter.  All bends at ffc_r; the lowest
    run is as deep as the cable's length needs.  Returns the centre line as ('line', p, q) / ('arc', centre, a0, a1)"""
    r = P['ffc_r']; st = 0.7
    free = P['ffc_len'] - 2 * P['ffc_insert']
    xc = a.x + st                                   # centre of the first half turn
    xl = a.x - 7.8 + P['ffc_ko'] + r                # centre of the second one: 7.8 left of the mouth is KEEPOUT_usb_kb
    z1 = a.z - 2 * r                                # run back under the carrier
    xv = b.x - st - r                               # the cable goes up to the adapter here
    r2 = r                                          # the second half turn takes up z1 - z2: settle the two together
    for _ in range(60):
        xl2 = xl - r + r2
        up = free - (2 * st + math.pi * r + math.pi * r2 + (xc - xl2) + (xv - r - xl2) + math.pi * r)
        z2 = b.z - 2 * r - up
        r2 = 0.5 * r2 + 0.25 * (z1 - z2)
    d90 = math.pi / 2
    segs = [('line', (a.x, a.z), (xc, a.z)), ('arc', (xc, a.z - r), r, -d90, d90), ('line', (xl2, z1), (xc, z1)),
            ('arc', (xl2, z1 - r2), r2, d90, 3 * d90), ('line', (xl2, z2), (xv - r, z2)), ('arc', (xv - r, z2 + r), r, -d90, 0.0),
            ('line', (xv, z2 + r), (xv, b.z - r)), ('arc', (xv + r, b.z - r), r, d90, 2 * d90), ('line', (xv + r, b.z), (b.x, b.z))]
    n = sum(math.hypot(q[2][0] - q[1][0], q[2][1] - q[1][1]) if q[0] == 'line' else q[2] * (q[4] - q[3]) for q in segs)
    return dict(segs=segs, length=n, width=width, low=z2, r2=r2,
                ok=abs(n - free) < 0.1 and up > 0 and r2 >= r - 0.5 and xc > xl2 and xv - r > xl2)


def ffc_keepout(P, f):
    """the cable's path as a band, ffc_ko to each side and 1 mm past its edges; starts 0.3 off the connectors"""
    k = P['ffc_ko']; hw = f['width'] / 2 + 1.0; v = (f['a'].y + f['b'].y) / 2
    out = []
    for i, q in enumerate(f['segs']):
        if q[0] == 'line':
            (x0, z0), (x1, z1) = q[1], q[2]
            x0 += 0.3 * (i == 0); x1 -= 0.3 * (i == len(f['segs']) - 1)
            if abs(z0 - z1) < 1e-6:
                out.append(box(min(x0, x1), v - hw, z0 - k, max(x0, x1), v + hw, z0 + k))
            else:
                out.append(box(x0 - k, v - hw, min(z0, z1), x0 + k, v + hw, max(z0, z1)))
        else:
            (cx_, cz), r, a0, a1 = q[1:]
            pts = lambda rr, A: V(cx_ + rr * math.cos(A), v - hw, cz + rr * math.sin(A))
            m = (a0 + a1) / 2; o, n = r + k, r - k
            w = Part.Wire([Part.Arc(pts(o, a0), pts(o, m), pts(o, a1)).toShape(), Part.makeLine(pts(o, a1), pts(n, a1)),
                           Part.Arc(pts(n, a1), pts(n, m), pts(n, a0)).toShape(), Part.makeLine(pts(n, a0), pts(o, a0))])
            out.append(Part.Face(w).extrude(V(0, 2 * hw, 0)))
    return out[0].fuse(out[1:]).removeSplitter()


def adapter_platform(L):
    """printed platform on the case floor that the USB HDMI Adapter clips into, in the adapter's frame (PCB top z = 0,
    port edge x = 0, y = 0 at the USB end).  Part of case_bottom.  The board goes in from above: the two hook arms at its
    short ends spring out and snap over the PCB.  Stops behind its inner edge take the push of a plug; the deck's flange,
    whose port cutouts are open at the bottom, slides down over the ports and takes the pull.
    Solids reach well below the floor; the caller clips them.  Returns (solid, slots to cut)"""
    P = L['P']; ad = PARTS['hdmi_ad']
    W_, D_, pt = ad['w'], ad['d'], ad['pcb_t']
    f = P['plat_fit']; wt = P['plat_wall']; deep = -60.0
    zs = -pt                                    # support face = PCB underside (the hooks hold it down on it)
    xi = -D_ - f                                # inner edge stop face
    x1 = -4.2                                   # port-side end, short of the case wall
    y0, y1 = 0.45, W_ - 0.45                    # body, a 0.6 slot in from each hook arm
    sol = []
    # body under the PCB, inward of the solder bumps by the ports (hollow: walls wt, top wt)
    body = box(xi, y0, deep, -12.0, y1, zs)
    body = body.cut(box(xi + wt, y0 + wt, deep - 1, -12.0 - wt, y1 - wt, zs - wt))
    sol.append(body)
    sol += [box(-12.0 - wt, y0, deep, x1, y0 + 1.0, zs), box(-12.0 - wt, y1 - 1.0, deep, x1, y1, zs)]   # rails under the short ends
    # stops behind the inner edge, clear of the two ribbon cables (KEEPOUT_ffc_*)
    for a_, b_ in ((y0, 2.0), (16.3, 19.3), (37.0, y1)):
        sol.append(box(xi - P['plat_stop'], a_, deep, xi, b_, 2.0))
    # hook arms: free-standing from the floor, a lip over each short end of the PCB (no parts there on the scan)
    ha, (hx0, hx1), lip = P['plat_hook_t'], P['plat_hook_x'], P['plat_hook_lip']
    for sg, ye in ((-1, -f), (+1, W_ + f)):
        arm = box(hx0, min(ye, ye + sg * ha), deep, hx1, max(ye, ye + sg * ha), 1.9)
        pts = [(ye, 0.1), (ye - sg * lip, 0.1), (ye - sg * lip, 0.5), (ye, 1.9), (ye, 0.1)]
        tip = Part.Face(Part.makePolygon([V(hx0, y_, z_) for y_, z_ in pts])).extrude(V(hx1 - hx0, 0, 0))
        sol += [arm, tip]
    return sol[0].fuse(sol[1:]).removeSplitter()


def describe(L):
    c = ', '.join('%s %.3f' % kv for kv in L['cons'].items())
    return ('scale %.2f (needs: %s)\n  case %.1f x %.1f (+pin heads), closed about %.1f mm at the front, %.1f at the back\n'
            '  caps planned %.1f mm taller than the model (cap_extra); floor pocket under the keyboard %.2f mm (floor left %.2f)\n'
            '  detour -> battery gap %.1f   battery -> hinge shelf %.2f   panel front gap %.2f\n'
            '  width squeeze %.1f mm (middle x %.3f)   deck: battery gap %.2f, planned caps stand %.2f above it'
            % (L['s'], c, L['size'][0], L['size'][1], L['closed_front'], L['closed_back'],
               L['P']['cap_extra'], L['kb_pocket'], L['floor'] - L['kb_pocket'], L['detour_batt_gap'], L['shelf_gap'], L['panel_front_gap'],
               L['squeeze'], L['squeeze_f'], L['deck_batt_gap'], L['caps_above_deck']))


# ===========================================================================
# FreeCAD build
# ===========================================================================
def _gui():
    if App.GuiUp:
        import FreeCADGui as Gui
        return Gui
    return None


def step(msg, fit=False):
    App.Console.PrintMessage('build_case: %s\n' % msg)
    print('[%s] %s' % (time.strftime('%H:%M:%S'), msg))
    G = _gui()
    if G:
        try:
            if fit:
                G.SendMsgToActiveView('ViewFit')
            G.updateGui()
        except Exception:
            pass


def read_cached(path):
    os.makedirs(CACHE, exist_ok=True)
    c = os.path.join(CACHE, os.path.basename(path) + '.brep')
    if os.path.exists(c) and os.path.getmtime(c) >= os.path.getmtime(path):
        s = Part.Shape(); s.read(c); return s
    s = Part.read(path)
    s.exportBrep(c)
    return s


def lightpipe_layout(L, P, T):
    """where the light pipe sits: teeth square to the deck, each foot straight over its LED"""
    bx, by = P['lp_led']; bt_ = L['batt']['t']
    zf = bt_[2] + PARTS['batt']['boxes']['pcb'][5] + P['lp_led_gap']
    leds = [T.l(bt_[0] + by, bt_[1] - (bx + (i - (P['lp_n'] - 1) / 2) * P['lp_pitch']), zf) for i in range(P['lp_n'])]
    vs = sorted(p.y for p in leds)
    vc = (vs[0] + vs[-1]) / 2
    sa, ca = math.sin(T.a), math.cos(T.a); dw1 = L['deck']['w'][1]
    L['lp'] = dict(u=bt_[0] + by, v=vc, teeth=[v - vc for v in vs],       # local frame: a = v - vc, b = u, w from the deck top
                   foot=lambda a: (zf - M['zp0'] * L['s'] - (vc + a) * sa) / ca - dw1)
    half = L['lp']['teeth'][-1] + P['lp_tooth'] / 2
    if half + 3.6 > P['lp_slot'][0] / 2 + 1e-2:
        L['notes'].append('light pipe: the LED row is too long for lp_slot (needs %.1f)' % (2 * half + 7.2))


LP_BLOCK = 9.3      # holder: depth of the guide block below the deck top; the comb's links and ears start here
LP_EAR = (1.9, 7.0)     # comb: ears outside the end teeth (width, height) that the holder's clips catch


def lp_prism(L, pts, t):
    """polygon in (a, w below/above the deck top) -> solid of thickness t across the row, in T"""
    Q = L['lp']; w1 = L['deck']['w'][1]
    p = [V(Q['u'] - t / 2, Q['v'] + a, w1 + w) for a, w in pts]
    return Part.Face(Part.makePolygon(p + p[:1])).extrude(V(t, 0, 0))


def lightpipe_comb_outline(L):
    """acrylic comb as one closed outline (a, w): teeth up to the holder's top face with a rounded end above it, wider below the links, feet cut parallel
    to the battery PCB, thin links between the teeth (little light crosses over), an ear on each end"""
    P, Q = L['P'], L['lp']; h, hf = P['lp_tooth'] / 2, P['lp_foot'] / 2; top = P['lp_flange']
    zl = -LP_BLOCK; link = 2.0; ew, eh = LP_EAR; ch = 1.0
    T_ = Q['teeth']; up, dn = [], []
    s = P['lp_dome']; R = (h * h + s * s) / (2 * s); b = math.asin(h / R); n = 12      # an arc through both corners, as short lines
    arc = [(R * math.sin(b * (2 * k / n - 1)), top + s - R * (1 - math.cos(b * (2 * k / n - 1)))) for k in range(n + 1)]
    for i, a in enumerate(T_):
        up += [(a - h, zl)] + [(a + x, w) for x, w in arc] + [(a + h, zl)]
        dn += [(a - hf, zl - eh)] if i == 0 else [(a - h, zl - link), (a - hf, zl - link - 2.0)]
        dn += [(a - hf, Q['foot'](a - hf)), (a + hf, Q['foot'](a + hf))]
        dn += [(a + hf, zl - eh)] if i == len(T_) - 1 else [(a + hf, zl - link - 2.0), (a + h, zl - link)]
    x0, x1 = T_[0] - h - ew, T_[-1] + h + ew
    return [(x0, zl - ch), (x0 + ch, zl)] + up + [(x1 - ch, zl), (x1, zl - ch), (x1, zl - eh)] + dn[::-1] + [(x0, zl - eh)]


def grow_outline(pts, d):
    """closed outline with every side moved out by d (sharp corners), for the laser's kerf"""
    n = len(pts); ccw = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) > 0
    out = []
    for i in range(n):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[(i + 1) % n]
        l1, l2 = math.hypot(x1 - x0, y1 - y0), math.hypot(x2 - x1, y2 - y1); k = d if ccw else -d
        n1, n2 = ((y1 - y0) / l1, -(x1 - x0) / l1), ((y2 - y1) / l2, -(x2 - x1) / l2)
        m = 1 + n1[0] * n2[0] + n1[1] * n2[1]
        out.append((x1 + k * (n1[0] + n2[0]) / m, y1 + k * (n1[1] + n2[1]) / m))
    return out


def lightpipe_holder(L):
    """printed holder.  From above it snaps into the deck slot: an arm at each end, rooted at the bottom of the block, hooks
    under the sheet, and a flange all round covers the slot.  Then the comb goes in from below until two clips catch under its
    ears.  Prints lying on its long side, so the arms bend along the layers; the flange needs support under that side"""
    P, Q = L['P'], L['lp']; f = P['lp_fit']; t = P['deck_t']
    half = Q['teeth'][-1] + P['lp_tooth'] / 2
    B = P['lp_slot'][1] - 2 * f                         # width across the row
    top, z = P['lp_flange'], -LP_BLOCK
    A = P['lp_slot'][0] / 2 - f                         # outer face of the arms
    at, ct, ft = 0.85, 0.8, 0.9                         # thickness of arms, clips and the feet that carry both
    bl = half + f + 1.0                                 # guide block half length; the arms need lp_hook of free travel outside it
    r = lambda sg, a0, w0, a1, w1: lp_prism(L, [(sg * a0, w0), (sg * a1, w0), (sg * a1, w1), (sg * a0, w1)], B)
    poly = lambda sg, pts: lp_prism(L, [(sg * a, w) for a, w in pts], B)
    ov = P['lp_flange_over']; fl = P['lp_slot'][0] / 2 + ov
    sol = [r(1, -bl, z, bl, top), lp_prism(L, [(-fl, 0), (fl, 0), (fl, top), (-fl, top)], P['lp_slot'][1] + 2 * ov)]
    ei = half + LP_EAR[0] + f                           # clip's inner face
    zb = z - LP_EAR[1] - 0.15                           # clip's catch face, under the ear
    hk = -t - 0.1                                       # hook's catch face, under the sheet
    ho, ci, g = A + P['lp_hook'], ei - P['lp_clip'], 0.4
    for sg in (-1, 1):
        sol += [r(sg, bl - 0.5, z, A, z + ft),          # foot
                poly(sg, [(A - at - g, z + ft), (A, z + ft), (A, -0.3), (A - at, -0.3), (A - at, z + ft + g)]),      # arm
                poly(sg, [(A - 0.1, hk), (ho, hk), (ho, hk - 0.5), (A - 0.1, hk - 4.0)]),                            # its hook
                poly(sg, [(ei, z + 0.1), (ei + ct + g, z + 0.1), (ei + ct + g, z), (ei + ct, z - g), (ei + ct, zb - 1.3), (ei, zb - 1.3)]),   # clip
                poly(sg, [(ei + 0.1, zb), (ci, zb), (ci, zb - 0.2), (ei + 0.1, zb - 1.3)])]                          # its lip
    h = P['lp_tooth'] / 2 + f
    win = [lp_prism(L, [(a - h, z - 1), (a + h, z - 1), (a + h, top + 1), (a - h, top + 1)], P['lp_t'] + 2 * P['lp_fit_t'])
           for a in Q['teeth']]
    w1 = L['deck']['w'][1]
    for sa in (-1, 1):                                  # bevels past the slot's rounded corners, below the flange
        for sb in (-1, 1):
            c, b, e = Q['v'] + sa * A, Q['u'] + sb * B / 2, 0.3
            q = [V(b + sb, c + sa, w1 + z - 1), V(b - sb * e, c + sa, w1 + z - 1), V(b - sb * e, c, w1 + z - 1), V(b, c - sa * e, w1 + z - 1), V(b + sb, c - sa * e, w1 + z - 1)]
            win.append(Part.Face(Part.makePolygon([p + V(0, 0, hk - z + 1) for p in q + q[:1]])).extrude(V(0, 0, -hk)))
    return sol[0].fuse(sol[1:]).cut(win).removeSplitter()


def lightpipe_slot(L):
    """cutter for the deck, in T"""
    P, Q = L['P'], L['lp']; ln, wd, r = P['lp_slot']; w0 = L['deck']['w'][0]
    b = Part.makeBox(wd, ln, 10, V(Q['u'] - wd / 2, Q['v'] - ln / 2, w0 - 5))
    return b.makeFillet(r, [e for e in b.Edges if abs(e.Vertexes[0].Point.z - e.Vertexes[-1].Point.z) > 5])


def write_bottom_halves(out):
    """case_bottom cut across the middle of its width, as two extra STEPs for a printer too small for the whole part.
    Run it through fresh_bottom_halves(): at the end of a full build the same cut gives an invalid right half (cause unknown)"""
    shape = Part.read(os.path.join(out, 'case_bottom.step')); b = shape.BoundBox; xm = (b.XMin + b.XMax) / 2
    for n, x0, x1 in (('left', b.XMin - 5, xm), ('right', xm, b.XMax + 5)):
        h = shape.common(box(x0, b.YMin - 5, b.ZMin - 5, x1, b.YMax + 5, b.ZMax + 5))
        if len(h.Solids) != 1 or not h.isValid():
            raise RuntimeError('case_bottom_%s: %d solids, valid %s' % (n, len(h.Solids), h.isValid()))
        h.Solids[0].exportStep(os.path.join(out, 'case_bottom_%s.step' % n))


def fresh_bottom_halves():
    """write_bottom_halves in a FreeCAD of its own"""
    code = "import sys; sys.path.insert(0, %r); import build_case as W; W.write_bottom_halves(W.OUT); print('HALVES ' + 'OK')" % HERE
    p = subprocess.run([os.path.join(App.getHomePath(), 'bin', 'freecadcmd'), '-c', code], timeout=300, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if b'HALVES OK' not in p.stdout:
        raise RuntimeError('case bottom halves: ' + p.stdout.decode(errors='replace')[-500:])


def back_panel(L):
    """flat panel over the window in the back wall, drawn as seen from behind the case (h = -x, z): the outline with its three
    screw tabs, the screw holes and the hexagons of the steel grille, all as ('L', p, q) and ('A', centre, r, a0, a1) loops"""
    P, B, s, X = L['P'], M['back_panel'], L['s'], L['fx']; f = P['bp_fit']
    x0, z0, x1, z1 = B['rect']; l, b, r_, t = -X(x1 * s) + f, z0 * s + f, -X(x0 * s) - f, z1 * s - f
    R = B['tab_r'] * s * L['squeeze_f'] - f             # the width squeeze made two of the round recesses a little narrower
    (cr, ct, cl) = [(-X(x * s), z * s) for x, z in B['screws']]       # right, top, left as seen from behind
    kr, kt, kl = (math.sqrt(R * R - d * d) for d in (cr[0] - r_, ct[1] - t, l - cl[0]))
    ar, at, al = math.atan2(kr, r_ - cr[0]), math.atan2(ct[1] - t, kt), math.atan2(kl, l - cl[0])
    out = [('L', (l, b), (r_, b)), ('L', (r_, b), (r_, cr[1] - kr)), ('A', cr, R, -ar, ar), ('L', (r_, cr[1] + kr), (r_, t)),
           ('L', (r_, t), (ct[0] + kt, t)), ('A', ct, R, -at, math.pi + at), ('L', (ct[0] - kt, t), (l, t)),
           ('L', (l, t), (l, cl[1] + kl)), ('A', cl, R, al, 2 * math.pi - al), ('L', (l, cl[1] - kl), (l, b))]
    x0, z0, x1, z1 = B['win']; w0, w1 = -X(x1 * s), -X(x0 * s); v0, v1 = z0 * s, z1 * s
    af, web = P['bp_hex']; p = af + web; rh = af / math.sqrt(3); dv = p * math.sqrt(3) / 2
    rows = int((v1 - v0 - 2 * rh) // dv) + 1; n = int((w1 - w0 - af) // p) + 1
    hexes = []
    for j in range(rows):
        k = n - (j % 2)                                 # every other row one shorter: symmetric
        for i in range(k):
            c = ((w0 + w1) / 2 + (i - (k - 1) / 2) * p, (v0 + v1) / 2 + (j - (rows - 1) / 2) * dv)
            q = [(c[0] + rh * math.cos(math.radians(60 * m + 30)), c[1] + rh * math.sin(math.radians(60 * m + 30))) for m in range(6)]
            hexes.append([('L', a, e) for a, e in zip(q, q[1:] + q[:1])])
    return dict(outline=out, screws=[cr, ct, cl], hexes=hexes)


def back_panel_shape(L, grille, t):
    """the panel in the case, its inner face on the screw tabs"""
    B = back_panel(L); y = M['back_panel']['tab_y'] * L['s']; q = lambda p: V(-p[0], y, p[1])

    def wire(loop):
        es = []
        for e in loop:
            if e[0] == 'L':
                es.append(Part.makeLine(q(e[1]), q(e[2])))
            else:
                _, c, r_, a0, a1 = e
                es.append(Part.Arc(*[q((c[0] + r_ * math.cos(a), c[1] + r_ * math.sin(a))) for a in (a0, (a0 + a1) / 2, a1)]).toShape())
        return Part.Wire(es)
    sh = Part.Face(wire(B['outline'])).extrude(V(0, t, 0))
    cut = [Part.makeCylinder(L['P']['bp_hole'] / 2, t + 2, V(-c[0], y - 1, c[1]), V(0, 1, 0)) for c in B['screws']]
    if grille:
        cut += [Part.Face(wire(h)).extrude(V(0, t + 2, 0)).translated(V(0, -1, 0)) for h in B['hexes']]
    sh = sh.cut(cut)
    return sh.Solids[0] if len(sh.Solids) == 1 else sh


def write_back_panel_dxf(L, path, grille):
    B = back_panel(L); loops = [B['outline']] + (B['hexes'] if grille else [])
    pts = [p for e in B['outline'] for p in (e[1:] if e[0] == 'L' else [(e[1][0] + e[2] * math.cos(a), e[1][1] + e[2] * math.sin(a))
                                            for a in [e[3] + (e[4] - e[3]) * i / 180 for i in range(181)]])]
    ox, oy = min(p[0] for p in pts), min(p[1] for p in pts); ents = []
    for e in (e for loop in loops for e in loop):
        if e[0] == 'L':
            ents.append('0\nLINE\n8\n0\n10\n%.4f\n20\n%.4f\n30\n0\n11\n%.4f\n21\n%.4f\n31\n0\n' % (e[1][0] - ox, e[1][1] - oy, e[2][0] - ox, e[2][1] - oy))
        else:
            ents.append('0\nARC\n8\n0\n10\n%.4f\n20\n%.4f\n30\n0\n40\n%.4f\n50\n%.4f\n51\n%.4f\n'
                        % (e[1][0] - ox, e[1][1] - oy, e[2], math.degrees(e[3]) % 360, math.degrees(e[4]) % 360))
    for c in B['screws']:
        ents.append('0\nCIRCLE\n8\n0\n10\n%.4f\n20\n%.4f\n30\n0\n40\n%.4f\n' % (c[0] - ox, c[1] - oy, L['P']['bp_hole'] / 2))
    write_dxf(path, ents)


def write_outline_dxf(pts, path):
    """R12 DXF of one closed outline, or a list of them, in mm, moved to the origin"""
    lines = pts if isinstance(pts[0], list) else [pts]
    ox, oy = min(p[0] for l in lines for p in l), min(p[1] for l in lines for p in l)
    ents = ['0\nLINE\n8\n0\n10\n%.4f\n20\n%.4f\n30\n0\n11\n%.4f\n21\n%.4f\n31\n0\n' % (a[0] - ox, a[1] - oy, b[0] - ox, b[1] - oy)
            for l in lines for a, b in zip(l, l[1:] + l[:1])]
    write_dxf(path, ents)


def ray(shape, p0, p1):
    """solid segments along p0->p1 as (d0, d1) distances from p0"""
    c = shape.common(Part.makeLine(p0, p1))
    d = (p1 - p0); n = d.Length; d.normalize()
    out = []
    for e in c.Edges:
        a = (e.Vertexes[0].Point - p0).dot(d); b = (e.Vertexes[-1].Point - p0).dot(d)
        out.append((min(a, b), max(a, b)))
    return sorted(out)


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(x, y, z0, z1, r):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0))


def cylx(r, x0, x1, y, z):
    return Part.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))


def old_features(L):
    """features of your case that this build has no use for: (solids to cut, solids to fill)"""
    s, X, W_ = L['s'], L['fx'], M['width']
    x0, x1, y0, y1, z0, z1 = M['ledge_side_cut']
    b = lambda xa, xb: box(X(xa * s), y0 * s, z0 * s, X(xb * s), y1 * s, z1 * s)
    cut = [b(x0, x1), b(W_ - x1, W_ - x0)]
    x0, x1, y0, y1, zt, ch = M['old_blades']                 # they stand on the wall's 45 deg foot: put that back
    xw, fl = X((W_ - x0) * s), L['floor']
    cut.append(box(X((W_ - x1) * s), y0 * s, fl, xw, y1 * s, zt * s + 0.5))
    pts = [V(xw - ch * s, y0 * s, fl), V(xw, y0 * s, fl), V(xw, y0 * s, fl + ch * s)]
    fill = [Part.Face(Part.makePolygon(pts + pts[:1])).extrude(V(0, (y1 - y0) * s, 0))]
    x0, x1, y0, y1, z0, z1 = M['old_recess']                 # flush with the wall's inside; the hole up to the outside engraving
    fill.append(box(X((W_ - x1) * s), y0 * s, z0 * s, X((W_ - x0) * s), y1 * s, z1 * s))
    y, z, r = M['old_hole']
    fill.append(cylx(r * s, X((W_ - x0) * s) - 0.5, L['width'] - 0.25, y * s, z * s))
    return cut, fill


def corner_outside(base, sg, L):
    """everything outside the bevelled front corner of the case (1.5 mm inside its outer face), for the column that stands in it"""
    best = None
    for f in base.Faces:
        if isinstance(f.Surface, Part.Plane) and f.BoundBox.YMax < -150 * L['s'] and (f.CenterOfMass.x < L['cx']) == (sg > 0):
            n = f.normalAt(0, 0)
            if n.z < -0.3 and n.x * sg < -0.3 and n.y < -0.3 and (best is None or f.Area > best[0].Area):
                best = (f, n)
    f, n = best
    return Part.makeBox(200, 200, 60, V(-100, -100, 0)).transformed(App.Placement(f.CenterOfMass - n * 1.5, App.Rotation(V(0, 0, 1), n)).toMatrix())


def rear_gusset(L):
    """45 deg wedge from the left wall up to your rear ledge, above the battery board and in front of its barrel jack"""
    T, xl, s = L['T'], L['xl'], L['s']
    x1 = L['fx'](12.0 * s) - 0.2                              # the ledge's inner edge; its front corner is cut off at 45 deg
    zu = lambda y: M['zp0'] * s + M['k'] * y - 8.0            # just inside the ledge's sloping underside
    faces = []
    for y, x in ((-45.8, x1 - 5.8), (-40.0, x1), (-21.0, x1)):
        p = [V(xl - 0.5, y, zu(y)), V(x, y, zu(y)), V(xl, y, zu(y) - (x - xl)), V(xl - 0.5, y, zu(y) - (x - xl))]
        faces.append(Part.makePolygon(p + p[:1]))
    return Part.makeLoft(faces, True, True)


def insert_of(P, thread):
    return P['insert_m25'] if thread == 'M2.5' else P['insert_m2']


def csk(P, u, v, w_face, sg):
    """90 deg countersink for the M2.5 flat head: the head's top face at w_face, the shank going toward sg * w"""
    r0 = P['fh_cone_d'] / 2; r1 = P['relief_m25'] / 2
    return Part.makeCone(r0, r1, r0 - r1, V(u, v, w_face), V(0, 0, sg))


def redrill_pins(shape, s, d):
    """fill the scaled pin bores and re-drill them at d (keeps a standard pin)"""
    if not d:
        return shape
    ay, az = M['hinge_axis'][0] * s, M['hinge_axis'][1] * s
    rs = M['pin_r'] * s
    spans = []
    for f in shape.Faces:
        su = f.Surface
        if 'Cylinder' in str(type(su)) and abs(su.Axis.x) > 0.99 and abs(su.Radius - rs) < 0.02:
            bb = f.BoundBox; spans.append((bb.XMin, bb.XMax))
    if not spans:
        return shape
    fill = [cylx(rs + 0.02, x0, x1, ay, az) for x0, x1 in spans]
    cut = [cylx(d / 2, x0 - 0.01, x1 + 0.01, ay, az) for x0, x1 in spans]
    return shape.fuse(fill).cut(cut).removeSplitter()


def squeeze_shape(shape, s, D, sx):
    """take D mm out of the width: only the slab between sx (scale-1 x) is narrowed, the ends move rigidly"""
    if not D:
        return shape
    xa, xb = sx[0] * s, sx[1] * s
    f = (xb - xa - D) / (xb - xa)
    big = 2000.0
    left = shape.common(Part.makeBox(xa + big, 2 * big, 2 * big, V(-big, -big, -big)))
    mid = shape.common(Part.makeBox(xb - xa, 2 * big, 2 * big, V(xa, -big, -big)))
    right = shape.common(Part.makeBox(big, 2 * big, 2 * big, V(xb, -big, -big)))
    m = App.Matrix(); m.A11 = f; m.A14 = xa * (1 - f)
    mid = mid.transformGeometry(m)
    right.translate(V(-D, 0, 0))
    out = left.fuse([mid, right]).removeSplitter()
    sol = out.Solids
    if len(sol) == 1:
        out = sol[0]
    print('  squeeze: %d solid(s), valid %s, volume %.0f' % (len(sol), out.isValid(), out.Volume))
    return out


def width_room(base, top, L0):
    """how much width could come out (mm), per constraint, measured on the scaled (unsqueezed) parts"""
    P, T, s = L0['P'], L0['T'], L0['s']
    kb, dt, cx = PARTS['kb'], PARTS['detour'], L0['cx']
    room = {}
    room['lid: panel + bezel screws'] = ((M['lid_wall'][1] - M['lid_wall'][0]) * s
                                         - (PARTS['panel']['long'] + 2 * P['panel_gap'] + 2 * 8.0))
    if P['host'] == 'cm4':   # battery, post, USB-C plug, carrier, FFC gap, adapter (partly in the wall)
        C = PARTS['cm4']; ad = PARTS['hdmi_ad']
        in_wall = (L0['width'] - L0['xr']) - P['flange_inset'] - P['deck_t'] - P['ad_edge_gap']
        room['back row: battery, post, CM4 carrier + adapter'] = (L0['xr'] - L0['xl']) - (
            P['batt_side_gap'] + PARTS['batt']['d'] + 10 + P['usbc_plug_ko']
            + (C['boxes']['pcb'][3] - C['dwg_boxes']['usb_c'][0]) + P['ffc_gap'] + ad['d'] - in_wall)
    else:
        room['back row: battery, Pi + deck posts'] = (L0['xr'] - L0['xl']) - (
            P['batt_side_gap'] + PARTS['batt']['d'] + 10 + P['pi_w'] + P['pi_side_gap'])

    def side_margin(u_half, v, w):
        out = []
        for sg in (1, -1):
            p0 = T.g(cx, v, w); p1 = T.g(cx + sg * 400, v, w)
            r = ray(base, p0, p1)
            if r and r[0][0] > u_half:
                out.append(r[0][0] - u_half)
        return min(out) if out else None

    kc, dc = L0['kb']['t'], L0['detour']['t']
    ce = P['cap_extra']
    m_any, m_mid = [], []
    for v in [kc[1] + y for y in (-45.2, -30, -15, 0, 15, 30, 45.2)]:
        for w in (kc[2] - 2.0, kc[2] + 5.3, kc[2] + kb['cap_top'] + ce):
            m = side_margin(104.85, v, w)
            if m is not None:
                m_any.append(m)
                if abs(v - kc[1]) <= 30:
                    m_mid.append(m)
    for v in [dc[1] + y for y in (dt['ymin'], 0, dt['ymax'])]:
        for w in (dc[2] - 2.0, dc[2] + dt['cap_top'] + ce):
            m = side_margin(105.1, v, w)
            if m is not None:
                m_any.append(m); m_mid.append(m)
    room['keyboard/detour vs walls (1 mm clear)'] = 2 * (min(m_any) - 1.0)
    room['deck posts beside keyboard/detour'] = 2 * (min(m_mid) - (P['deck_post_od'] + 2.0))
    return room


def run(export=True, check=True, **over):
    t0 = time.time()
    G = _gui()
    L0 = compute(dict(squeeze=0.0), **over)     # unsqueezed: width_room() measures the scaled parts before the squeeze
    s, T, P = L0['s'], L0['T'], L0['P']
    step(describe(L0))

    # ---------------- document
    if DOC_NAME in App.listDocuments():
        App.closeDocument(DOC_NAME)
    doc = App.newDocument(DOC_NAME)
    if G:
        G.ActiveDocument = G.getDocument(DOC_NAME)

    colors = {}

    def feat(name, shape, color=None, transp=0, grp=None, place=None):
        o = doc.addObject('Part::Feature', name)
        o.Shape = shape
        if place is not None:
            o.Placement = place
        if color:
            colors[name] = (color, transp)
        if G and color:
            o.ViewObject.ShapeColor = color
            o.ViewObject.Transparency = transp
        if grp is not None:
            grp.addObject(o)
        doc.recompute()
        if G:
            G.updateGui()
        return o

    bottom = doc.addObject('App::Part', 'Bottom')
    lid = doc.addObject('App::Part', 'Lid')

    # ---------------- user parts, scaled
    step('reading your case parts')
    base = read_cached(BASE_FILE).copy(); base.scale(s, V(0, 0, 0))
    top = read_cached(LID_FILE).copy(); top.scale(s, V(0, 0, 0))
    ref_b = feat('your_base_scaled', base, (0.35, 0.35, 0.38), 0, bottom)
    ref_t = feat('your_lid_scaled', top, (0.30, 0.30, 0.33), 55, lid)
    if G:
        G.activeDocument().activeView().viewIsometric()
    step('scaled your base and lid by %.2f' % s, fit=True)

    # ---------------- width squeeze (only the middle slab; ends + hinge stay exact)
    room = width_room(base, top, L0)
    dmax = min(room.values())
    D = P['squeeze'] if P['squeeze'] is not None else math.floor(P['squeeze_frac'] * max(dmax, 0) * 2) / 2
    step('width room: ' + ', '.join('%s %.1f' % kv for kv in room.items()) + '  -> most %.1f, taking %.1f mm' % (dmax, D))
    meas = dict(squeeze=D, width_room=room, width_room_max=dmax)
    if D:
        base = squeeze_shape(base, s, D, P['squeeze_x'])
        top = squeeze_shape(top, s, D, P['squeeze_x'])
        ref_b.Shape = base; ref_t.Shape = top
        doc.recompute()
        step('squeezed the width by %.1f mm' % D, fit=True)

    # measurements on the lid -> right wall at the Modos board
    L1 = compute(meas, **over)
    mb_w = L1['board_bot'] + PARTS['mb']['top']
    vm = L1['mb']['t'][1] + 36.5
    r = ray(top, T.g(L1['cx'], vm, mb_w), T.g(L1['width'] + 10, vm, mb_w))
    if r:
        meas['lid_wall_r_at_mb'] = L1['cx'] + r[0][0]
    L = compute(meas, **over)
    L['width_room'] = room; L['width_room_max'] = dmax
    step('lid right wall at the Modos height: x %.1f' % meas.get('lid_wall_r_at_mb', -1))

    # ---------------- boards
    kbP = PARTS['kb']
    PR = lambda key: os.path.join(STEP_DIR, PARTS[key]['file'])
    imp = {}
    for key, name, place, col, grp in (
            ('kb', 'keyboard_syndrome', T.place(L['kb']['t']), (0.3, 0.45, 0.7), bottom),
            ('detour', 'detour_extension', T.place(L['detour']['t']), (0.6, 0.4, 0.6), bottom),
            ('batt', 'battery_board', App.Placement(V(*L['batt']['t']), App.Rotation(V(0, 0, 1), -90)), (0.8, 0.3, 0.3), bottom),
            ('panel', 'eink_panel_ED103TC2', T.place(L['panel']['t'], App.Rotation(V(1, -1, 0), 180)), (0.9, 0.9, 0.88), lid),
            ('mb', 'modos_mb_r1p3', T.place(L['mb']['t']), (0.95, 0.55, 0.1), lid),
            ('adapter', 'modos_mega_adapter', T.place(L['adapter']['t']), (0.9, 0.8, 0.2), lid)):
        step('placing %s' % name)
        shp = read_cached(PR(key))
        if key == 'detour':   # keyswitch replaces the EC11: drop the encoder from the model
            e = PARTS['detour']['boxes']['encoder']
            shp = shp.cut(box(e[0] - 1, e[1] - 1, e[2] - 0.05, e[3] + 1, e[4] + 1, e[5] + 1))
            name = 'detour_extension'
        imp[key] = feat(name, shp, col, 0, grp, place)
    pb = L['pi_box']
    if P['host'] == 'pi4':
        feat('PLACEHOLDER_raspberry_pi', box(pb[0], pb[1], pb[2], pb[3], pb[4], pb[2] + P['pi_pcb_t']).fuse(
            box(pb[0] + 2, pb[1] + 2, pb[2] + P['pi_pcb_t'], pb[3], pb[4] - 2, pb[5])), (0.2, 0.6, 0.2), 60, bottom)
    if P['host'] == 'cm4':
        step('placing the CM4 carrier and the USB HDMI Adapter')
        cm4_build(L, P, T, feat, bottom)
    if P['cap_extra'] > 0:   # envelope of the taller planned caps, for the clash check
        kc_, dc_ = L['kb']['t'], L['detour']['t']
        kk = PARTS['kb']['boxes']['keycaps']; dk = PARTS['detour']['boxes']['keycaps']
        env = [Part.makeBox(kk[3] - kk[0], kk[4] - kk[1], P['cap_extra'], V(kc_[0] + kk[0], kc_[1] + kk[1], kc_[2] + kk[5])),
               Part.makeBox(dk[3] - dk[0], dk[4] - dk[1], P['cap_extra'], V(dc_[0] + dk[0], dc_[1] + dk[1], dc_[2] + dk[5])),
               Part.makeBox(18, 18, dk[5] + P['cap_extra'] - 10.2,
                            V(L['detour_extra_key'][0] - 9, L['detour_extra_key'][1] - 9, dc_[2] + 10.2))]   # cap on the switch where the EC11 was
        feat('ENVELOPE_planned_caps', T.shape(Part.makeCompound(env)), (0.2, 0.9, 0.9), 70, bottom)
    hw = []
    af = P['standoff_af']; rr_ = af / math.sqrt(3)
    for m in L['plate_mounts']:
        if m['populated']:
            pts = [V(m['u'] + rr_ * math.cos(math.radians(30 + 60 * k)), m['v'] + rr_ * math.sin(math.radians(30 + 60 * k)), m['w_top'])
                   for k in range(7)]
            hw.append(Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, m['L'])))
    if hw:
        feat('hw_plate_standoffs', T.shape(Part.makeCompound(hw)), (0.85, 0.7, 0.3), 0, bottom)
    step('boards placed', fit=True)

    # ---------------- base: keep-outs, bosses, inserts, plug hole
    step('cutting keyboard/detour keep-outs and adding base bosses')
    floor = L['floor']
    above_floor = box(-50, -400, floor + 0.01, 500, 50, 200)
    ko = []
    kc = L['kb']['t']
    kb_ko = Part.makeBox(211.2, 92.4, (L['lidbot'] + 2) - (kc[2] - 2.0), V(kc[0] - 105.6, kc[1] - 46.2, kc[2] - 2.0))
    bc = kbP['boxes']['bottom_components']
    kb_ko = kb_ko.fuse(Part.makeBox(bc[3] - bc[0] + 1, bc[4] - bc[1] + 1, 5.0,
                                    V(kc[0] + bc[0] - 0.5, kc[1] + bc[1] - 0.5, kc[2] - 4.8)))
    ko.append(T.shape(kb_ko))
    dc = L['detour']['t']; dB = PARTS['detour']['boxes']['pcb']
    ko.append(T.shape(Part.makeBox(dB[3] - dB[0] + 1, dB[4] - dB[1] + 1, (L['lidbot'] + 2) - (dc[2] - 2.0),
                                   V(dc[0] + dB[0] - 0.5, dc[1] + dB[1] - 0.5, dc[2] - 2.0))))
    fl_min = box(-50, -400, P['floor_min'], 500, 50, 200)
    ko = [ko[0].common(fl_min), ko[1].common(above_floor)]   # keyboard may pocket the floor

    solids, cuts = [], []
    for b in L['bosses']:
        rr = b['od'] / 2
        c = cyl(b['x'], b['y'], 0.6, b['z1'], rr)
        if 'clip_ymin' in b:
            c = c.common(box(b['x'] - rr - 1, b['clip_ymin'], 0, b['x'] + rr + 1, b['y'] + rr + 1, b['z1'] + 1))
        solids.append(c)
        dia, dep = insert_of(P, b['thread'])
        rel = P['relief_m25'] if b['thread'] == 'M2.5' else P['relief_m2']
        cuts += [cyl(b['x'], b['y'], b['z1'] - dep, b['z1'] + 0.2, dia / 2),
                 cyl(b['x'], b['y'], b['z1'] - dep - P['relief_depth'], b['z1'], rel / 2)]
    floor_clip = box(-50, -400, 0.6, 500, 50, 200)
    for b in L['tilt_bosses']:
        rr = b['od'] / 2
        c = T.shape(Part.makeCylinder(rr, 80, V(b['u'], b['v'], b['w1'] - 80))).common(floor_clip)
        solids.append(c)
        if b.get('foot'):
            fod, fdr = b['foot']
            solids.append(T.shape(Part.makeCylinder(fod / 2, 80, V(b['u'], b['v'], b['w1'] - fdr - 80))).common(floor_clip))
        if b.get('bottom_screw'):   # screw comes up through the floor into the standoff
            wh = b['w_head']
            cuts += [T.shape(Part.makeCylinder(P['relief_m25'] / 2, b['w1'] - wh + 2, V(b['u'], b['v'], wh - 1))),
                     T.shape(csk(P, b['u'], b['v'], wh, +1)),
                     T.shape(Part.makeCylinder(P['fh_bore_d'] / 2, 12, V(b['u'], b['v'], wh - 12)))]
            if b['seat']:           # the standoff's foot goes into the floor
                cuts.append(T.shape(Part.makeCylinder(P['standoff_seat_d'] / 2, 3, V(b['u'], b['v'], b['w1']))))
        if not b.get('thread'):
            continue
        dia, dep = insert_of(P, b['thread'])
        rel = P['relief_m25'] if b['thread'] == 'M2.5' else P['relief_m2']
        cuts += [T.shape(Part.makeCylinder(dia / 2, dep + 0.2, V(b['u'], b['v'], b['w1'] - dep))),
                 T.shape(Part.makeCylinder(rel / 2, dep + P['relief_depth'], V(b['u'], b['v'], b['w1'] - dep - P['relief_depth'])))]
    dw0 = L['deck']['w'][0]
    for r_ in L['deck_ribs']:      # deck supports on the walls
        u0 = r_['u'] - r_['sg'] * 1.0; u1 = r_['u'] + r_['sg'] * r_['ext']
        w0 = r_['w0'] if r_['w0'] is not None else dw0 - 80
        blk = T.shape(Part.makeBox(abs(u1 - u0), 10.0, dw0 - w0, V(min(u0, u1), r_['v'] - 5.0, w0)))
        if r_['w0'] is None:
            blk = blk.common(box(-50, -400, 2.0, 500, 50, 200))     # not down to 0.6: it would come out of the bevel under the wall
            if r_.get('corner'):
                blk = blk.cut(corner_outside(base, r_['sg'], L))
        solids.append(blk)
        uc = r_['u'] + r_['sg'] * (r_.get('hole_in') or P['side_screw_in'])
        dia, dep = insert_of(P, 'M2.5')
        cuts += [T.shape(Part.makeCylinder(dia / 2, dep + 0.2, V(uc, r_['v'], dw0 - dep))),
                 T.shape(Part.makeCylinder(P['relief_m25'] / 2, dep + P['relief_depth'], V(uc, r_['v'], dw0 - dep - P['relief_depth'])))]
        L['deck_posts'] = L['deck_posts'] + [(uc, r_['v'])]
        if r_.get('gusset'):
            solids.append(rear_gusset(L))
    solids.append(box(L['batt_corner'][0], L['batt_corner'][1], 0.6, L['batt_corner'][2], L['batt_corner'][3], L['batt']['t'][2]))
    if P['host'] == 'cm4':   # opening in the right wall that the deck flange drops into
        Q = L['cm4']; tv0, tv1 = Q['tab_v']; sc = P['slot_clear']
        u_s = L['xr'] - 1.0
        cuts.append(T.shape(Part.makeBox(L['width'] + 5 - u_s, tv1 - tv0 + 2 * sc, 20 - (Q['w_fb'] - sc),
                                         V(u_s, tv0 - sc, Q['w_fb'] - sc))))
        # your rear screw ledge on that wall reaches in over the adapter: gone along the opening, or the deck can't drop in
        u_l = L['xr'] - 11.0
        cuts.append(T.shape(Part.makeBox(u_s + 0.5 - u_l, tv1 - tv0 + 2 * sc, 20 - (Q['w_fb'] - sc), V(u_l, tv0 - sc, Q['w_fb'] - sc))))
    pl = L['plug']
    cuts.append(Part.makeCylinder(P['plug_hole_d'] / 2, 12 * s, V(pl['x'], L['yb'] - 2, pl['z']), V(0, 1, 0)))
    old_cut, old_fill = old_features(L)
    nb = base.cut(ko + old_cut).fuse(solids + old_fill).cut(cuts)
    if P['host'] == 'cm4':   # the adapter's platform, after the wall/ledge cuts (it stands under them)
        Q = L['cm4']
        pf = adapter_platform(L); pf.transformShape(T.place((Q['u_ao'], Q['ad_v'][0], Q['ad_pcb_top'])).toMatrix())
        pf = pf.common(box(-50, -400, floor - 0.5, 500, 50, 200))
        L['platform'] = pf
        nb = nb.fuse(pf)
    nb = redrill_pins(nb, s, P['keep_pin_d']).removeSplitter()
    doc.removeObject(ref_b.Name)
    case_bottom = feat('case_bottom', nb, (0.25, 0.25, 0.27), 0, bottom)
    feat('back_panel', back_panel_shape(L, True, P['bp_t']), (0.55, 0.57, 0.6), 0, bottom)
    step('base done')

    # ---------------- lower deck (flat sheet in T), shaped to the inner walls at its height
    step('lower deck')
    dw0, dw1 = L['deck']['w']
    Tm = T.inv.toMatrix()
    bl = base.copy(); bl.transformShape(Tm)                      # your walls, in T
    vf, vb = L['deck']['v_front'] - 2.0, L['deck']['v_back']
    slab = Part.makeBox(L['xr'] - L['xl'] + 4.0, vb - vf, dw1 - dw0, V(L['xl'] - 2.0, vf, dw0))
    pcs = slab.cut(bl).Solids
    probe = V(L['cx'], L['kb']['t'][1], (dw0 + dw1) / 2)
    pcs = [p for p in pcs if p.isInside(probe, 0.01, True)] or sorted(slab.cut(bl).Solids, key=lambda p: -p.Volume)[:1]
    dp = pcs[0]
    c = P['deck_clear']
    # the inner front face at deck height (ignore the recesses in it): innermost hit of rays going forward
    wm = (dw0 + dw1) / 2; hits = []
    for i in range(25):
        u_ = L['xl'] + 30 + i * (L['xr'] - L['xl'] - 60) / 24
        r = ray(dp, V(u_, L['kb']['t'][1], wm), V(u_, vf - 1, wm))
        if r:
            hits.append(L['kb']['t'][1] - r[0][1])
    v_clip = max(hits) if hits else vf
    # clip to the straight inner faces so nothing pokes into wall openings/recesses, then erode by c
    dp = dp.common(Part.makeBox(L['xr'] - L['xl'], vb - v_clip, 10, V(L['xl'], v_clip, dw0 - 5)))
    er = dp
    for du, dv in ((c, 0), (-c, 0), (0, c), (0, -c), (0.7 * c, 0.7 * c), (-0.7 * c, 0.7 * c), (0.7 * c, -0.7 * c), (-0.7 * c, -0.7 * c)):
        t_ = dp.copy(); t_.translate(V(du, dv, 0)); er = er.common(t_)
    deck_l = er.removeSplitter()
    if len(deck_l.Solids) > 1:
        deck_l = max(deck_l.Solids, key=lambda x: x.Volume)
    # the wall tops dip up to 0.25 below the deck's top at the front corners: without this the sheet keeps a thin skin over them
    under = max((f_ for f_ in deck_l.Faces if abs(f_.CenterOfMass.z - dw0) < 1e-4 and abs(f_.normalAt(0, 0).z) > 0.999), key=lambda f_: f_.Area)
    deck_l = deck_l.common(Part.Face(under.OuterWire).extrude(V(0, 0, dw1 - dw0))).removeSplitter()
    deck_l = deck_l.cut([Part.makeBox(h[2] - h[0], h[3] - h[1], 10, V(h[0], h[1], dw0 - 5)) for h in L['deck']['holes']] +
                        [Part.makeCylinder(P['relief_m25'] / 2, 10, V(u_, v_, dw0 - 5)) for u_, v_ in L['deck_posts']] +
                        ([lightpipe_slot(L)] if P['lp'] else []) + ([power_pipe.slot(L)] if P['pb'] else []))
    deck_flat, bend_lines = deck_l, []
    if P['host'] == 'cm4':
        deck_l, deck_flat, bend_lines = deck_flange(L, P, deck_l)
    L['n_deck_screws'] = len(L['deck_posts'])
    deck_plate = feat('deck_plate', T.shape(deck_l), (0.55, 0.45, 0.20), 0, bottom)
    if P['lp']:
        lp_h = lightpipe_holder(L); lp_c = lp_prism(L, lightpipe_comb_outline(L), P['lp_t'])
        feat('lightpipe_holder', T.shape(lp_h), (0.15, 0.15, 0.15), 0, bottom)
        feat('lightpipe_comb', T.shape(lp_c), (0.6, 0.9, 1.0), 50, bottom)
    if P['pb']:
        pb_h = power_pipe.holder(L); pb_o = power_pipe.outlines(L)
        feat('power_holder', T.shape(pb_h), (0.15, 0.15, 0.15), 0, bottom)
        for n, o in zip(('power_button', 'power_led_pipe'), pb_o):
            feat(n, T.shape(power_pipe.prism(L, o, P['lp_t'])), (0.6, 0.9, 1.0), 50, bottom)
        feat('power_switch', power_pipe.switch(L, PARTS['batt']['boxes']['pcb'][5]), (0.1, 0.45, 0.8), 0, bottom)
    step('deck done', fit=True)

    # ---------------- lid: ledge out, bezel pocket, bosses, Modos cut-outs
    step('lid: removing the rear ledge, cutting the bezel pocket, adding bosses')
    wl0, wl1 = M['lid_wall'][0] * s, M['lid_wall'][1] * s
    ly0, ly1, lw = M['lid_ledge']
    v0 = T.v_at(ly0 * s, 3.0) - 0.5; v1 = T.v_at(ly1 * s, 3.0)
    lcut = [T.shape(Part.makeBox(wl1 - wl0, v1 - v0, lw * s + 1, V(wl0, v0, -1)))]
    br = L['bezel']['rect']; bw0, bw1 = L['bezel']['w']
    lcut.append(T.shape(Part.makeBox(br[2] - br[0] + 0.6, br[3] - br[1] + 0.6, bw1 - bw0 + 1.0, V(br[0] - 0.3, br[1] - 0.3, bw0 - 1.0))))
    nt = top.cut(lcut)

    def skin(u, v, w_from):
        rr = ray(nt, T.g(u, v, w_from), T.g(u, v, w_from + 40))
        return (w_from + rr[0][0]) if rr else None

    lsol, lc2 = [], []
    for kind, pts, w0f, od, thread in (
            ('bezel', L['bezel_screws'], lambda: bw1, 6.0, P['bezel_screw']),
            ('mb', L['mb_holes'], lambda: L['mb_pcb_top'], 5.5, 'M2'),
            ('pad', L['panel_pads'], lambda: L['panel']['t'][2] + 0.3, 5.0, None),
            ('guide', L['adapter_guides'], lambda: L['board_bot'] - 0.5, 2.5, None)):
        for (u_, v_) in pts:
            w0 = w0f()
            ws = skin(u_, v_, w0 + 0.05)
            if ws is None:
                L['notes'].append('no lid skin above %s boss at (%.1f, %.1f)' % (kind, u_, v_)); continue
            lsol.append(T.shape(Part.makeCylinder(od / 2, ws + 1.0 - w0, V(u_, v_, w0))))
            if thread:
                dia, dep = insert_of(P, thread)
                rel = P['relief_m25'] if thread == 'M2.5' else P['relief_m2']
                rd = min(P['relief_depth'], ws - P['lid_skin_min'] - w0 - dep)     # never thin the lid's outside
                if rd < 0:
                    L['notes'].append('%s insert at (%.1f, %.1f): only %.1f mm of lid left over the pocket' % (kind, u_, v_, ws - w0 - dep))
                lc2 += [T.shape(Part.makeCylinder(dia / 2, dep + 0.2, V(u_, v_, w0 - 0.2))),
                        T.shape(Part.makeCylinder(rel / 2, dep + max(rd, 0.0), V(u_, v_, w0)))]
    # Modos: USB-C slot through the right wall, button strip + LED window through the skin
    if P['modos_cutouts']:
        uc = L['usb_cut']
        lc2.append(T.shape(Part.makeBox(30, uc[2] - uc[0], uc[3] - uc[1], V(L['mb_box'][3] - 2, uc[0], uc[1]))))
        bc_ = L['btn_cut']
        lc2.append(T.shape(Part.makeBox(bc_[2] - bc_[0], bc_[3] - bc_[1], 30, V(bc_[0], bc_[1], L['mb_box'][5] - 1))))
        le = L['led_cut']
        lc2.append(T.shape(Part.makeBox(le[2] - le[0], le[3] - le[1], 30, V(le[0], le[1], L['mb_box'][5] - 1))))
    nt = nt.fuse(lsol).cut(lc2)
    nt = redrill_pins(nt, s, P['keep_pin_d']).removeSplitter()
    doc.removeObject(ref_t.Name)
    case_top = feat('case_top', nt, (0.30, 0.30, 0.33), 0, lid)

    # bezel (FR4/steel, flat in T)
    bez = Part.makeBox(br[2] - br[0], br[3] - br[1], bw1 - bw0, V(br[0], br[1], bw0))
    w_ = L['window']
    bez = bez.cut(Part.makeBox(w_[2] - w_[0], w_[3] - w_[1], 10, V(w_[0], w_[1], bw0 - 5)))
    bez = bez.cut([Part.makeCylinder(P['relief_m25'] / 2, 10, V(u_, v_, bw0 - 5)) for u_, v_ in L['bezel_screws']])       # plain holes: the heads sit on the steel
    bezel_local = bez
    bezel = feat('lid_bezel', T.shape(bez), (0.15, 0.30, 0.15), 0, lid)
    step('lid done', fit=True)

    a = P['lid_angle'] or 0.0
    ay, az = M['hinge_axis'][0] * s, M['hinge_axis'][1] * s
    lid.Placement = App.Placement(V(0, 0, 0), App.Rotation(V(1, 0, 0), -a), V(0, ay, az))
    doc.recompute()

    if export:
        os.makedirs(OUT, exist_ok=True)
        for o, n in ((case_bottom, 'case_bottom'), (case_top, 'case_top'), (bezel, 'lid_bezel')):
            o.Shape.exportStep(os.path.join(OUT, n + '.step'))
            write_stl(o.Shape, os.path.join(OUT, n + '.stl'))
        for n, g, t in (('back_panel_hex', True, P['bp_t']), ('back_panel_mesh', False, 0.5)):     # the mesh is drawn 0.5 thick
            back_panel_shape(L, g, t).exportStep(os.path.join(OUT, n + '.step'))
            write_back_panel_dxf(L, os.path.join(OUT, n + '.dxf'), g)
        bottom_diagram.write(L, case_bottom.Shape, {o.Name: o.Shape.BoundBox for o in doc.Objects if o.isDerivedFrom('Part::Feature')},
                             os.path.join(OUT, 'bottom_hardware.pdf'))
        write_bezel_dxf(L, os.path.join(OUT, 'bezel.dxf'))
        if P['host'] == 'cm4':      # platform on a scrap of floor, and the flange strip, for a printed fit test
            Q = L['cm4']
            pb = L['platform'].BoundBox
            hp = L['platform'].fuse(box(pb.XMin - 2, pb.YMin - 2, floor - 1.5, pb.XMax + 0.5, pb.YMax + 2, floor)).removeSplitter()
            strip = deck_l.common(box(Q['u_ao'] - 24.0, Q['tab_v'][0], -60, 400, Q['tab_v'][1], 10))
            for shp, n in ((hp, 'adapter_platform_testfit'), (strip, 'flange_testfit')):
                shp.exportStep(os.path.join(OUT, n + '.step')); write_stl(shp, os.path.join(OUT, n + '.stl'))
        if P['lp']:
            pr = lp_h.copy(); pr.rotate(V(0, 0, 0), V(0, 1, 0), 90)     # lying on its long side, as printed
            bb = pr.BoundBox; pr.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
            pr.exportStep(os.path.join(OUT, 'lightpipe_holder.step')); write_stl(pr, os.path.join(OUT, 'lightpipe_holder.stl'))
            comb = grow_outline(lightpipe_comb_outline(L), P['lp_kerf'] / 2)
            write_outline_dxf(comb, os.path.join(OUT, 'lightpipe_comb.dxf'))
            write_svg(os.path.join(OUT, 'lightpipe_comb.svg'), comb)
        if P['pb']:
            pr = pb_h.copy(); pr.rotate(V(0, 0, 0), V(0, 1, 0), 90)     # on its long side, as printed
            bb = pr.BoundBox; pr.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
            pr.exportStep(os.path.join(OUT, 'power_holder.step')); write_stl(pr, os.path.join(OUT, 'power_holder.stl'))
            cut, x = [], 0.0
            for o in pb_o:                              # the two pieces side by side, 3 mm apart, feet down
                o = grow_outline(o, P['lp_kerf'] / 2); x0, y0 = min(p[0] for p in o), min(p[1] for p in o)
                cut.append([(a - x0 + x, w - y0) for a, w in o]); x = max(p[0] for p in cut[-1]) + 3.0
            write_outline_dxf(cut, os.path.join(OUT, 'power_pipes.dxf')); write_svg(os.path.join(OUT, 'power_pipes.svg'), cut)
        deck_plate.Shape.exportStep(os.path.join(OUT, 'deck_plate.step'))
        write_face_dxf(deck_flat, dw0, os.path.join(OUT, 'deck_plate.dxf'))   # flat pattern, cuts only (bend position: report.md)
        fcstd, asm = os.path.join(HERE, DOC_NAME + '.FCStd'), os.path.join(OUT, 'inktop_assembly.step')
        doc.Meta = dict(doc.Meta, colors=json.dumps(colors))
        try:
            if G:
                color_model.prepare(); color_model.apply(doc)
                import ImportGui
                ImportGui.export([bottom, lid], asm)
                doc.saveAs(fcstd)
            else:                       # colours need the GUI: a windowless FreeCAD adds them to the saved file
                doc.saveAs(fcstd)
                for n in color_model.run(fcstd, asm):
                    step('colours: ' + n)
        except Exception as e:          # grey, but complete
            step('COLOURS FAILED, the model is saved without them: %s' % e)
            import Import
            Import.export([bottom, lid], asm)
            if G:
                doc.saveAs(fcstd)
        write_report(L)
        fresh_bottom_halves()
        step('exported to %s' % OUT)
    step('build took %.0f s' % (time.time() - t0), fit=True)
    if check:
        import check_case as C
        importlib.reload(C)
        C.check(doc, L)
    return doc, L


def cm4_parts(P, hs=None):
    """the carrier in its own board frame (parts.PARTS['cm4'], PCB top z = 0): {name: shape}.
    hs = (L, W, h) heatsink as resolved by cm4_layout (P['heatsink'] may leave h open)"""
    C = PARTS['cm4']; b = C['boxes']
    shp = read_cached(os.path.join(STEP_DIR, C['file']))
    if P['cm4_remove_jacks']:      # cut only above the PCB bottom, so H2 under the USB stack stays
        for k in ('usb_stack', 'rj45'):
            x0, y0, z0, x1, y1, z1 = b[k]
            shp = shp.cut(box(x0 - 0.3, y0 - 0.3, -1.2, x1 + 0.3, y1 + 0.3, z1 + 1))
    out = dict(carrier=shp)
    out['carrier_dwg'] = Part.makeCompound([box(*v) for k, v in C['dwg_boxes'].items() if k != 'ffc_hdmi1'])  # H2 is in the STEP
    r = C['cm4_rect']; z0 = C['cm4_stack']; z1 = z0 + C['cm4_t']
    cm = box(r[0], r[1], z0, r[2], r[3], z1)
    for (x, y) in C['cm4_holes']:
        cm = cm.cut(cyl(x, y, z0 - 1, z1 + 1, 1.35))
    out['cm4'] = cm
    hs = hs or P['heatsink']
    if hs and hs[2]:
        hl, hw, hh = hs
        cxm, cym = (r[0] + r[2]) / 2 + P['heatsink_off'][0], (r[1] + r[3]) / 2 + P['heatsink_off'][1]
        out['heatsink'] = box(cxm - hl / 2, cym - hw / 2, z1, cxm + hl / 2, cym + hw / 2, z1 + hh)
    if P['cm4_m2']:
        # card 22 wide, n = 30 | 42 long.  The two standoff holes are 12 apart, so both put the connector end at
        # x ~ -15.5 (hole + n); the socket itself is in carrier_dwg (m2_conn), from the DWG
        n = int(P['cm4_m2'][2:])
        sx, sy = C['m2_holes'][0 if n == 42 else 1]
        x0 = sx - 1.75
        out['m2'] = box(x0, sy - 11.0, -C['pcb_t'] - P['m2_h'], -15.45, sy + 11.0, -C['pcb_t'])   # to the socket centre (DWG)
    return out


def cm4_top(P):
    """height of the carrier stack above the PCB top, toward the deck (CM4 + heatsink), and what sticks up beyond it"""
    C = PARTS['cm4']
    h = C['cm4_stack'] + C['cm4_t'] + ((P['heatsink'] or (0, 0, 0))[2] or 0.0)
    allb = dict(C['boxes'], **C['dwg_boxes'])
    tall = {k: allb[k][5] for k in ('header_40p', 'hdmi0', 'key1', 'fan', 'usb_c') if allb[k][5] > h}
    if not P['cm4_remove_jacks']:
        tall.update({k: C['boxes'][k][5] for k in ('usb_stack', 'rj45')})
    return h, tall


def cm4_build(L, P, T, feat, grp):
    """carrier + adapter + cable keep-outs as document objects (host='cm4')"""
    Q = L['cm4']; C = PARTS['cm4']; ad = PARTS['hdmi_ad']
    pl = T.place(Q['t'])
    parts_ = cm4_parts(P, Q['hs'])
    for key, name, col, tr in (('carrier', 'cm4_carrier', (0.1, 0.45, 0.2), 0), ('carrier_dwg', 'cm4_carrier_dwg', (0.1, 0.6, 0.3), 40),
                               ('cm4', 'cm4_module', (0.15, 0.55, 0.15), 0), ('heatsink', 'cm4_heatsink', (0.8, 0.5, 0.25), 0),
                               ('m2', 'cm4_m2', (0.2, 0.2, 0.2), 30)):
        if key in parts_:
            feat(name, parts_[key], col, tr, grp, pl)
    # gap pad (compressed) on the heatsink
    hl, hw_, hh = Q['hs']; r_ = C['cm4_rect']
    hx, hy = (r_[0] + r_[2]) / 2 + P['heatsink_off'][0], (r_[1] + r_[3]) / 2 + P['heatsink_off'][1]
    z0 = C['cm4_stack'] + C['cm4_t'] + hh
    feat('gap_pad', box(hx - hl / 2, hy - hw_ / 2, z0, hx + hl / 2, hy + hw_ / 2, z0 + Q['pad_built']), (0.6, 0.6, 0.9), 40, grp, pl)
    # USB HDMI Adapter (measured), in line with the carrier, ports through the flange
    feat('hdmi_adapter', read_cached(os.path.join(STEP_DIR, ad['file'])), (0.2, 0.4, 0.8), 0, grp, T.place((Q['u_ao'], Q['ad_v'][0], Q['ad_pcb_top'])))
    # lowest point of the carrier (its Shape carries its Placement; the Bottom part is unplaced)
    L['cm4_low_z'] = min(o.Shape.BoundBox.ZMin for o in grp.Group if o.Name in ('cm4_carrier', 'cm4_carrier_dwg', 'cm4_m2'))
    for name, shp in cm4_keepouts(L, P, T).items():
        feat(name, shp, (1.0, 0.85, 0.0), 75, grp)


def cm4_keepouts(L, P, T):
    """cable routes kept free (no cable modelling): 5 V battery -> carrier USB-C, internal USB pigtails from the
    desoldered USB-A pads (bottom side) down for the keyboard and toward the hinge (Glider, lid cabling on hold)"""
    Q = L['cm4']; C = PARTS['cm4']; bt = PARTS['batt']['boxes']
    u0, v0, wp = Q['t']; pb = wp - C['pcb_t']
    out = {}
    # 5 V: from the battery board's USB-A 1 (its +X end, under the PCB) up and across to the USB-C plug
    bb = L['yb'] - L['P']['batt_back_gap']
    y0, y1 = bb - bt['usb_a_1'][3] - 1.0, bb - bt['usb_a_1'][0] + 1.0
    bz = L['batt']['t'][2]
    z5 = L['floor'] + L['P']['cable_5v_up']
    xr0 = Q['usbc_left'] - P['usbc_plug_ko']
    ub = C['dwg_boxes']['usb_c']
    pv0, pv1 = v0 + ub[1] - 2.0, v0 + ub[4] + 2.0
    plug_z = T.g(xr0, (pv0 + pv1) / 2, wp + ub[5] + 2.0).z
    py0 = min(T.g(0, pv0, wp).y, y0); py1 = max(T.g(0, pv1, wp).y, y0 + 8.0)   # stays in front of the hinge shelf
    out['KEEPOUT_5v'] = Part.makeCompound([
        box(L['batt_right'], y0, bz + bt['usb_a_1'][2], L['batt_right'] + 10.0, y1, z5 + 6.0),     # up-angle plug / pigtail
        box(L['batt_right'], y0, z5, xr0 + 8.0, y1, z5 + 6.0),                            # across, clear of the floor
        box(xr0, py0, z5, xr0 + 8.0, py1, plug_z),                                           # riser to the plug
        T.shape(Part.makeBox(P['usbc_plug_ko'], pv1 - pv0, ub[5] + 4.0, V(xr0, pv0, wp - 2.0)))])   # right-angle USB-C plug
    # USB pigtails: wires leave the bottom side between the M.2 socket and H2, below the M.2 envelope
    ux0, ux1 = u0 - 9.5, u0 - 1.0
    w_low = pb - (P['m2_h'] + 1.0)
    out['KEEPOUT_usb_kb'] = T.shape(Part.makeBox(ux1 - ux0, 15.0, pb - (w_low - 5.0), V(ux0, v0 + 20.0, w_low - 5.0)))
    for n, f in Q['ffc'].items():
        out['KEEPOUT_ffc_' + ('hdmi' if 'HDMI' in n else 'usb')] = T.shape(ffc_keepout(P, f))
    out['KEEPOUT_usb_glider'] = T.shape(Part.makeBox(ux1 - ux0, Q['v_back'] - (v0 + 35.0), 6.0, V(ux0, v0 + 35.0, pb - 6.0)))
    return out


def deck_flange(L, P, deck_l):
    """one 90 deg bend down at the right edge: formed deck (T-local solid), flat pattern, bend lines"""
    Q = L['cm4']; t = P['deck_t']; r = Q['r']; BA = Q['BA']
    dw0, dw1 = L['deck']['w']
    tv0, tv1 = Q['tab_v']; tl = tv1 - tv0
    uc, uo, w_bt, w_fb = Q['u_c'], Q['uo'], Q['w_bt'], Q['w_fb']
    u_m = L['xr'] - P['deck_clear'] - 0.5          # tab starts inside the main deck edge
    tab = Part.makeBox(uc - u_m, tl, t, V(u_m, tv0, dw0))
    bend = Part.makeCylinder(r + t, tl, V(uc, tv0, dw0 - r), V(0, 1, 0)).cut(
        Part.makeCylinder(r, tl, V(uc, tv0, dw0 - r), V(0, 1, 0))).common(Part.makeBox(r + t + 1, tl, r + t + 1, V(uc, tv0, dw0 - r)))
    fl = Part.makeBox(t, tl, w_bt - w_fb, V(uo - t, tv0, w_fb))
    relief = [Part.makeBox(uo + 1 - (uc - 0.5), t, (dw1 + 1) - (w_bt - 0.5), V(uc - 0.5, v_, w_bt - 0.5)) for v_ in (tv0, tv1 - t)]
    ports = [Part.makeBox(t + 2, c[2] - c[0], c[3] - (w_fb - 1), V(uo - t - 1, c[0], w_fb - 1)) for c in Q['cuts']]   # open at the bottom
    formed = deck_l.fuse([tab, bend, fl]).cut(relief + ports).removeSplitter()
    # flat pattern: the flange unrolled outward (+u); bend allowance BA = pi/2 (r + K t)
    uf = uc + BA                                      # flange flat starts here
    ftab = Part.makeBox(uf + (w_bt - w_fb) - u_m, tl, t, V(u_m, tv0, dw0))
    frel = [Part.makeBox(BA + 1.0, t, t + 2, V(uc - 0.5, v_, dw0 - 1)) for v_ in (tv0, tv1 - t)]
    fports = [Part.makeBox(c[3] - (w_fb - 1), c[2] - c[0], t + 2, V(uf + (w_bt - c[3]), c[0], dw0 - 1)) for c in Q['cuts']]
    flat = deck_l.fuse(ftab).cut(frel + fports).removeSplitter()
    Q['flat_extent'] = uf + (w_bt - w_fb)
    lines = [('BEND_DOWN_90_R%.1f' % r, uc + BA / 2, tv0, uc + BA / 2, tv1),
             ('BEND_TANGENTS', uc, tv0, uc, tv1), ('BEND_TANGENTS', uf, tv0, uf, tv1)]
    return formed, flat, lines


def write_face_dxf(shape_local, w, path, extra=()):
    """R12 DXF of the face of a flat part lying at height w in T (x = across, y = up the slope).
    extra: (layer, u0, v0, u1, v1) lines in the same frame, e.g. bend lines on their own layer"""
    f = max([f for f in shape_local.Faces if abs(f.CenterOfMass.z - w) < 1e-4 and abs(f.normalAt(0, 0).z) > 0.999],
            key=lambda f: f.Area)
    bb = f.BoundBox; ox, oy = bb.XMin, bb.YMin
    ents = []
    for e in f.Edges:
        cu = e.Curve
        if 'Circle' in str(type(cu)) and e.isClosed():
            ents.append('0\nCIRCLE\n8\n0\n10\n%.4f\n20\n%.4f\n30\n0\n40\n%.4f\n' % (cu.Center.x - ox, cu.Center.y - oy, cu.Radius))
            continue
        pts = e.discretize(Deflection=0.01) if 'Line' not in str(type(cu)) else [e.Vertexes[0].Point, e.Vertexes[-1].Point]
        for a, b in zip(pts, pts[1:]):
            ents.append('0\nLINE\n8\n0\n10\n%.4f\n20\n%.4f\n30\n0\n11\n%.4f\n21\n%.4f\n31\n0\n' % (a.x - ox, a.y - oy, b.x - ox, b.y - oy))
    for lay, u0_, v0_, u1_, v1_ in extra:
        ents.append('0\nLINE\n8\n%s\n62\n1\n10\n%.4f\n20\n%.4f\n30\n0\n11\n%.4f\n21\n%.4f\n31\n0\n'
                    % (lay, u0_ - ox, v0_ - oy, u1_ - ox, v1_ - oy))
    write_dxf(path, ents)


def write_bezel_dxf(L, path):
    """R12 DXF in the bezel's own plane: x = across, y = up the slope from the bezel's front edge"""
    br = L['bezel']['rect']; w = L['window']
    ox, oy = br[0], br[1]
    ents = []

    def rect(x0, y0, x1, y1):
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
        for (a, b), (c, d) in zip(pts, pts[1:]):
            ents.append('0\nLINE\n8\n0\n10\n%.4f\n20\n%.4f\n30\n0\n11\n%.4f\n21\n%.4f\n31\n0\n' % (a - ox, b - oy, c - ox, d - oy))
    rect(*br); rect(*w)
    for (u, v) in L['bezel_screws']:
        ents.append('0\nCIRCLE\n8\n0\n10\n%.4f\n20\n%.4f\n30\n0\n40\n%.4f\n' % (u - ox, v - oy, L['P']['relief_m25'] / 2))
    write_dxf(path, ents)


def cm4_report(L):
    Q = L['cm4']; P = L['P']; C = PARTS['cm4']; t = P['deck_t']; ad = PARTS['hdmi_ad']
    hl, hw_, hh = Q['hs']
    T = L['T']; u0, v0, wp = Q['t']
    out = ['', '## CM4 carrier (Waveshare CM4-IO-BASE-A), on posts from the floor', '',
           'Components up, port edge (+X) toward the right wall, 40-pin header at the back. '
           'Placed at u %.1f, v %.1f (board origin, T frame); PCB from y %.1f to %.1f.' % (u0, v0, T.g(u0, v0, wp).y, T.g(u0, v0 + 55.88, wp).y), '',
           '### Stack-up (deck underside down, mm)', '', '| layer | thickness | w at its bottom |', '|---|---|---|']
    w = L['deck']['w'][0]
    for name, d in (('gap pad %.1f, compressed by %.1f' % (P['pad_t'], P['pad_t'] - Q['pad_built']), Q['pad_built']),
                    ('copper heatsink %.0f x %.0f (to be machined/found)' % (hl, hw_), hh),
                    ('CM4 module', C['cm4_t']), ('DF40HC(3.0) stack', C['cm4_stack'])):
        w -= d
        out.append('| %s | %.2f | %.2f |' % (name, d, w))
    out += ['| PCB top | | %.2f |' % wp,
            '', '- **Carrier posts: 4, printed with the case bottom**, %.1f to %.1f mm tall, M2.5 insert on top, on the Pi-pattern holes. The board is screwed down from above before the deck goes on; nothing hangs from the deck.'
            % tuple(f([(T.g(u_, v_, Q['w_post']).z - L['floor']) / math.cos(T.a) for u_, v_ in Q['holes']]) for f in (min, max)),
            '- 40-pin header (9.0) stays on: **%.1f mm** under the deck. HDMI0 6.0, KEY1 5.5, fan header 8.5 (assumed) are lower.' % Q['header_gap'],
            '- Bottom side: deepest part is the M.2 socket (6.7 below the PCB%s); lowest point z %.1f, floor %.2f: **%.1f mm** free below.'
            % (', SSD %s in the check' % P['cm4_m2'] if P['cm4_m2'] else ', no SSD', L.get('cm4_low_z', float('nan')), L['floor'],
               L.get('cm4_low_z', float('nan')) - L['floor']),
            '- %.1f mm kept free left of the carrier for a right-angle USB-C plug.' % P['usbc_plug_ko'],
            '- The Pi\'s deck post moved in front of the carrier (%.1f mm between the carrier and the detour).' % Q['post_room'],
            '', '### Right-side deck flange (one 90° bend down) and the USB HDMI Adapter', '',
            '| item | value |', '|---|---|',
            '| sheet | %.1f, inside bend radius %.1f, K %.2f, bend allowance %.2f |' % (t, Q['r'], P['k_factor'], Q['BA']),
            '| flange | %.1f deep from the deck top, %.1f long (along the wall) |' % (Q['flange_h'], Q['tab_v'][1] - Q['tab_v'][0]),
            '| flat flange past the bend | %.1f |' % Q['flange_flat'],
            '| port cutouts -> bend tangent | %.1f (min 2 × t = %.1f) |' % (Q['cut_to_bend'], 2 * t),
            '| wall opening | flange length + 2 × %.1f, down to %.1f below the deck top |' % (P['slot_clear'], Q['flange_h'] + P['slot_clear']),
            '| adapter (measured, %.1f × %.2f) | components up, PCB top %.1f below the deck (min %.1f for the cutouts), port edge %.2f inside the flange; no mounting holes: clips into a platform on the case floor; the flange\'s port cutouts are open at the bottom and slide down over the ports |'
            % (ad['w'], ad['d'], Q['ad_drop'], Q['ad_drop_min'], P['ad_edge_gap']),
            '', 'Flat pattern: `deck_plate.dxf` (cuts only, no bend lines). Bend down 90°, inside radius %.1f, centre line **%.1f mm in from the flange\'s outer edge** on the flat sheet. Formed: `deck_plate.step`.' % (Q['r'], Q['BA'] / 2 + Q['w_bt'] - Q['w_fb']),
            '', '### FFC runs (carrier -> adapter)', '', '| cable | connector mouth to mouth | sideways offset | shortest cable (+ 2 x %.0f inserted) |' % P['ffc_insert'], '|---|---|---|---|']
    for n, f in Q['ffc'].items():
        out.append('| %s | %.1f | %+.1f | %.1f |' % (n, f['run'], f['side'], f['need']))
    out += ['', 'The kit\'s %.0f mm cables (contacts on opposite sides) are the right type. Slack loop, bends R%.1f or larger, kept free as `KEEPOUT_ffc_*`:' % (P['ffc_len'], P['ffc_r']), '']
    for n, f in Q['ffc'].items():
        out.append('- %s: %.1f mm outside the connectors, turns R%.1f and R%.1f, lowest run %.1f mm below the deck.'
                   % (n, f['length'], P['ffc_r'], f['r2'], L['deck']['w'][0] - f['low']))
    out += [
            '', '### Cable keep-outs (in the clash check)', '',
            '- `KEEPOUT_5v`: battery USB-A 1 (up-angle plug or pigtail) to a right-angle USB-C plug.',
            '- `KEEPOUT_usb_kb`: pigtail from the desoldered USB-A pads, out of the bottom side between the M.2 socket and H2; from there to the keyboard is still open.',
            '- `KEEPOUT_usb_glider`: same pads, back to the deck edge toward the hinge (the lid cabling is still on hold).']
    return out


def write_report(L):
    lines = ['# Inktop round %s -- your case, scaled' % ('4 (CM4 carrier)' if L['P']['host'] == 'cm4' else '3'), '', '```', describe(L), '```', '',
             '| item | value |', '|---|---|',
             '| scale | %.2f |' % L['s'],
             '| keyboard PCB bottom (w, below parting) | %.2f |' % L['kb_w'],
             '| lid boards need (w) | %.2f |' % L['lid_need_w'],
             '| lid skin plateau (w) | %.2f |' % (M['lid_skin'] * L['s']),
             '| bezel | %.1f x %.1f x %.1f |' % (L['bezel']['rect'][2] - L['bezel']['rect'][0],
                                                 L['bezel']['rect'][3] - L['bezel']['rect'][1], L['P']['bezel_t'])]
    lines += ['', '## Keyboard plate mounts (M2.5 F-F hex standoffs, %.1f mm AF)' % L['P']['standoff_af'], '',
              'Floor screws: M2.5 x 5 flat head from below. Thread = in the standoff; land = floor left between the cone and the standoff.', '',
              '| hole | x | row | space under plate | standoff | boss (- = pocket) | thread | land | fitted |', '|---|---|---|---|---|---|---|---|---|']
    for m in L.get('plate_mounts', []):
        hx, hy = PARTS['kb']['plate_holes'][m['i']]
        lines.append('| %d | %+.1f | %s | %.1f | %d mm | %+.1f | %.1f | %.1f | %s |' % (m['i'], hx, 'front' if hy < 0 else 'back',
                     m['h'], m['L'], m['boss'], m['engage'], m['land'], 'yes' if m['populated'] else 'spare'))
    lines += ['', 'Screws through the deck: %d.  Insert pockets are still the old straight ones: M2.5 %.2f x %.1f, M2 %.2f x %.1f.'
              % ((L.get('n_deck_screws', 0),) + L['P']['insert_m25'] + L['P']['insert_m2'])]
    if 'cm4' in L:
        lines += cm4_report(L)
    if 'lp' in L:
        P, Q = L['P'], L['lp']; o = lightpipe_comb_outline(L)
        lines += ['', '## Battery light pipe (LED position from a photo; the first comb fitted over the real LEDs)', '',
                  '- LEDs: %d, %.1f apart, row centred at board x %.1f, y %.1f, running front to back at the front right corner of the board.'
                  % ((P['lp_n'], P['lp_pitch']) + tuple(P['lp_led'])),
                  '- Deck slot %.1f x %.1f, corners R%.1f, centred at u %.1f, v %.1f.' % (tuple(P['lp_slot']) + (Q['u'], Q['v'])),
                  '- Comb: `lightpipe_comb.dxf`, %.1f mm clear acrylic, %.1f x %.1f; feet %.1f above the battery PCB, %.1f wide with %.1f between them.'
                  % (P['lp_t'], max(p[0] for p in o) - min(p[0] for p in o), max(p[1] for p in o) - min(p[1] for p in o), P['lp_led_gap'], P['lp_foot'], P['lp_pitch'] - P['lp_foot']),
                  '- The comb\'s DXF and SVG are drawn %.2f larger all round, for a %.2f mm laser kerf. Cut on the line.' % (P['lp_kerf'] / 2, P['lp_kerf']),
                  '- Holder: `lightpipe_holder.stl`, already lying the way it prints. The flange needs support under that side.']
    if 'pb' in L:
        lines += power_pipe.report(L)
    lines += ['', '## Width room (mm that could come out, per constraint)', '']
    lines += ['- %s: %.1f' % kv for kv in L.get('width_room', {}).items()]
    lines += ['- **taken: %.1f** (most %.1f)' % (L['squeeze'], L.get('width_room_max', 0))]
    if L['notes']:
        lines += ['', '## Notes'] + ['- ' + n for n in L['notes']]
    open(os.path.join(OUT, 'report.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    print(describe(compute()))
