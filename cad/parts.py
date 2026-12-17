"""
parts.py  --  board/part dimensions (PARTS) used by build_case.py; the rest is the round-2 layout code.

Pure python (no FreeCAD needed).  Used by:
  * inktop_case.FCMacro   -> builds the solids / assembly in FreeCAD
  * inktop_check.py       -> clearance report, SVG previews, deck-plate DXF

Coordinate frame (whole laptop, lid CLOSED):
  origin = outer front-left-bottom corner of the bottom case
  +X = right, +Y = toward the hinge (back), +Z = up
All units mm.  Edit PARAMS (or pass overrides to compute()) and re-run.

Measured part data (from the STEP files in ../steps) is in PARTS below.
"""
import math, copy

# ----------------------------------------------------------------------------
# PARAMETERS  (edit these)
# ----------------------------------------------------------------------------
PARAMS = dict(
    # --- general shell -------------------------------------------------------
    wall=2.4,            # side wall thickness, both halves
    floor_t=2.0,         # bottom case floor
    gap=1.0,             # generic part-to-part clearance
    lid_clear=1.0,       # tallest base part -> underside of bezel when closed
    base_h=None,         # bottom case height; None = auto from the stack
    lid_angle=0.0,       # 0 = closed, 110 = open (FreeCAD view only)

    # --- hinge: copied from the user's reference Body + LCD-Frame_v2 ---------
    # Axis along X, hinge_back in from the base back face and hinge_r below the
    # parting line.  Each end: 4 base knuckles interleaved with 3 lid knuckles
    # (pin through those only), then a lid 'spine' barrel runs between the ends
    # inside a clearance channel in the base.  The lid stops in front of the axis.
    hinge_r=6.0,         # knuckle / spine radius (Ø12)
    hinge_rc=6.062,      # clearance channel radius in the other half (Ø12.125)
    hinge_back=7.0,      # base back face -> axis
    hinge_lid_back=2.5,  # lid back face is this far in front of the axis
    hinge_front=1.0,     # knuckle front -> front of the hinge strip
    hinge_pitch=8.333,   # base knuckle pitch
    hinge_kb=4.0,        # base knuckle width (lid knuckle = pitch - kb - 2*gap = 4.1)
    hinge_gap=0.117,     # axial gap between knuckles
    hinge_n=4,           # base knuckles per end
    hinge_pin_d=3.05,    # Ø3 pin (or M3 screw, tight)
    hinge_pin_into_spine=3.0,
    hinge_cbore=(6.0, 2.0),  # pin-head counterbore in the outer base knuckle (d, depth)
    hinge_spine_bore=8.0,    # hollow spine (future cable route); 0 = solid
    hinge_fit=0.2,       # gap between the lid beak and the base hinge bar

    # --- layout mode ---------------------------------------------------------
    # 'deck'       : what was asked -- FR4 deck over battery+Pi, detour on top
    # 'rear_strip' : alternative -- detour on a low FR4 strip behind battery/Pi,
    #                hinge in front of the strip (knob stays outside the lid)
    detour_mode='deck',
    # 'full'    : full-size FR4 deck, keyboard PCB drops through a cut-out and the
    #             plate screws DOWN onto the deck from above (default, round 2)
    # 'partial' : round-1 deck behind the keyboard only; keyboard board-mounted from below
    deck_style='full',

    # --- keyboard (syndrome_main.step, origin = plate centre) ----------------
    kb_front_gap=2.0,    # inner front wall -> plate front edge
    kb_under=5.0,        # floor top -> PCB bottom (bottom components are 4.3)
    kb_plate_mounts='all',  # 'all' or list of indices into PARTS kb plate_holes (full deck)
    kb_cut_clear=0.3,    # deck cut-out clearance around the keyboard PCB
    kb_pcb_mounts=True,  # partial deck only: bosses under the 4 PCB edge U-notches
    kb_to_batt=10.0,     # plate back edge -> battery board front (deck posts live here)

    # --- battery board (battery_board_4x18650.step) --------------------------
    batt_side_gap=1.0,   # inner left wall -> board edge
    batt_back_gap=0.5,   # inner back wall -> board edge (barrel jack face)
    batt_under=9.0,      # floor top -> PCB bottom (2x9 header hangs 8.5 below)
    batt_boss_od=6.0,
    plug_hole_d=11.0,    # back-wall hole for the DC plug

    # --- raspberry pi placeholder (no STEP yet; Pi 4/5 footprint) ------------
    pi_w=85.0, pi_d=56.0, pi_pcb_t=1.4,
    pi_top=17.5,         # tallest part above PCB bottom (stacked USB-A on Pi4/5)
    pi_standoff=3.0,
    pi_side_gap=1.0, pi_back_gap=1.0,

    # --- deck plate (FR4, lasered) -------------------------------------------
    deck_t=1.6,
    deck_gap=1.0,        # tallest thing under the deck -> deck underside
    deck_post_od=7.0,
    deck_cable_slot_h=8.0,  # cable slot in the deck, in the gap between battery and Pi

    # --- detour extension (detour_extension.step, origin = PCB centre) ------
    detour_spacer=2.0,   # M2 spacer height deck -> detour PCB (switch pins hang 1.5)
    detour_back_gap=1.0,
    detour_x_offset=0.0,
    detour_top='switch', # 'switch' = keyswitch fitted instead of the EC11, 'knob' = EC11
    knob_extra=0.0,      # extra height of a knob above the EC11 shaft top
    enc_top=28.1,        # EC11 top above detour PCB bottom (model = 20mm shaft)

    # --- screen / lid ----------------------------------------------------------
    panel_gap=0.6,       # panel edge -> lid inner wall / margin
    lid_side_margin=6.5, # extra strip each side of panel for bezel screw bosses
    fpc_bend=4.0,        # room at hinge edge for the panel FPC 180deg fold
    bezel_t=1.6,         # separate front bezel (print or laser)
    bezel_win_margin=1.0,  # window grows this much past the active area
    lid_back_t=2.0,
    modos_gap_below=2.5, # panel back -> Modos board undersides
    lid_top_clear=0.5,
    btn_cut_margin=2.5,  # lid-back cut-out around the Modos side buttons + LEDs
    usb_cut=(12.0, 7.0), # lid right-wall slot for the Modos USB-C plug (y, z)

    # --- keyboard daughterboard (placeholder, JST to the keyboard) -------------
    db_w=16.0, db_l=40.0, db_h=6.0, db_standoff=3.0,

    # --- fasteners: heat-set inserts in the printed parts ---------------------
    insert_m25=(3.6, 4.5),   # (hole dia, depth) for M2.5 heat-set inserts
    insert_m2=(3.2, 3.5),    # (hole dia, depth) for M2 heat-set inserts
    relief_m25=2.7, relief_m2=2.3, relief_depth=4.0,
    boss_od=7.0, boss_od_m2=6.0,
)

# ----------------------------------------------------------------------------
# MEASURED PART DATA  (local coords of each STEP file, from the files)
# boxes are (xmin,ymin,zmin, xmax,ymax,zmax)
# ----------------------------------------------------------------------------
PARTS = dict(
    kb=dict(
        file='syndrome_main.step',
        boxes=dict(
            pcb=(-104.85, -40.7, 0.0, 104.85, 40.7, 1.6),
            plate=(-104.85, -45.2, 3.8, 104.85, 45.2, 5.3),
            switches=(-102.75, -36.08, -1.5, 102.75, 36.08, 13.2),
            keycaps=(-104.22, -37.55, 10.2, 104.22, 37.55, 15.7),
            bottom_components=(-48.8, -1.6, -4.3, 100.7, 36.5, 0.0),
        ),
        pcb_edge=40.7, plate_bot=3.8, pcb_t=1.6, cap_top=15.7, plate_half_d=45.2, w=209.7,
        plate_holes=[(x, s * 42.2) for s in (-1, 1) for x in (-66.8, -53.0, -37.6, 37.6, 53.0, 66.8)],  # d2.7 M2.5
        pcb_notch_holes=[(sx * 95.5, sy * 40.7) for sx in (-1, 1) for sy in (-1, 1)],  # d2.7 holes on PCB ears
        pcb_ears=[(sx, sy) for sx in (-1, 1) for sy in (-1, 1)],   # ears: |x| 92.7..98.3, |y| up to 43.5
        plate_pcb_spacers=[(sx * 103.85, sy * 37.35) for sx in (-1, 1) for sy in (-1, 1)],  # d2.0
    ),
    batt=dict(
        file='battery_board_4x18650.step',
        boxes=dict(
            pcb=(0, 0, 0, 77, 107, 1.6),
            holders=(0.3, 11.8, 1.6, 76.7, 91.4, 16.4),
            cells=(5.9, 13.45, 3.0, 71.1, 90.3, 21.0),   # 18650s: centre z=12, r=9
            jst_top=(5.4, 95.5, 1.6, 55.9, 107, 11.8),
            usb_a_1=(9.6, 97.0, -7.0, 22.6, 107, 0.0),
            usb_a_2=(30.5, 97.0, -7.0, 43.7, 107, 0.0),
            jst_4p_bottom=(48.2, 100.2, -5.6, 73.1, 107, 0.0),
            header_2x9=(21.4, 3.5, -8.5, 44.7, 8.5, 0.0),
            barrel=(0.0, 1.6, 1.6, 14.2, 10.6, 12.6),
        ),
        w=77.0, d=107.0, top=21.0, under=8.5,
        holes=[(18.85, 5.8), (73.85, 5.8), (3.4, 95.35), (73.8, 95.35)],  # d2.75 M2.5
        barrel_axis=(6.1, 7.1),  # (board y, z above pcb bottom); opening faces board -X
    ),
    detour=dict(
        file='detour_extension.step',
        boxes=dict(
            pcb=(-105.1, -15.2, 0.0, 105.1, 11.2, 1.6),
            switches=(31.13, -10.16, -1.5, 103.28, 4.84, 13.2),
            keycaps=(29.66, -11.63, 10.2, 104.75, 6.32, 15.7),
            encoder=(-102.2, -9.0, 1.6, -89.8, 4.2, 28.1),
            oled=(-80.2, -9.3, 1.6, -42.2, 2.7, 6.7),
        ),
        w=210.2, ymin=-15.2, ymax=11.2, cap_top=15.7,
        holes=[(-103.7, 8.2), (-28.6, 9.6), (48.2, 9.4), (86.1, 9.45)],   # d2.2 M2
        corner_holes=[(sx * 104.1, sy * 10.2) for sx in (-1, 1) for sy in (-1, 1)],  # d2.0
    ),
    panel=dict(
        file='eink_10p3_panel.step',
        boxes=dict(
            glass=(0, 0, 0, 174.4, 216.7, 0.78),
            front_parts=(0, 0, 0.78, 174.4, 216.7, 1.08),
            fpc_unfolded=(-33.1, 39.6, 0.78, 1.5, 177.1, 0.9),
            fpc_parts=(-14.1, 153.5, 0.9, -9.0, 172.5, 1.5),
        ),
        short=174.4, long=216.7, front=1.08,
        active=(13.6, 3.87, 170.85, 213.53),   # px0, py0, px1, py1
    ),
    mb=dict(
        file='mb_r1p3_with_parts.step',
        boxes=dict(
            pcb=(-3.5, -3.5, 0, 86.5, 76.5, 0.88),
            fpc_50p=(-2.43, 18.3, 0.96, 3.18, 47.7, 6.96),     # left edge, to the mega adapter
            fpc_16p=(-1.95, 3.8, 0.96, 3.18, 16.2, 6.96),
            usb_c=(79.23, 15.93, 0.16, 87.33, 27.27, 5.16),    # right edge, faces +X
            side_buttons=(80.5, 29.3, 0.46, 85.25, 57.7, 5.96),  # 3x EVQPUL, actuate toward +X
            # NOTE: this STEP is Glider R1.3 (matches Modos-Labs/glider pcb/mainboard R1.3 exactly).
            # The board in the build is a newer rev with 4 buttons: re-check holes and button strip.
            leds=(76.0, 55.13, 0.96, 77.6, 58.52, 3.96),
            fpga=(13.5, 22.1, 0.96, 30.5, 39.1, 2.51),
            mcu=(45.7, 50.23, 0.96, 61.7, 66.22, 2.46),
        ),
        t=0.88, top=6.96, right=87.33,
        holes=[(0.0, 0.0), (77.0, 48.5), (0.0, 73.0)],  # d2.2 M2
        usb=(79.43, 17.43, 0.46, 87.13, 25.77, 3.02),   # receptacle shell for the side-wall slot
        buttons=(80.5, 29.3, 85.25, 57.7),
    ),
    adapter=dict(
        file='mega_adapter_with_fpc.step',
        boxes=dict(
            pcb=(141.0, -93.9, 0.0, 200.0, -53.0, 1.51),
            connectors=(141.0, -92.9, -0.42, 199.25, -53.85, 7.58),
            fpc_stubs=(141.0, -92.9, -0.42, 199.25, -53.85, 10.59),
        ),
        top=7.58, bottom=0.42,
        holes=[],  # NONE in the model
    ),
    # Waveshare CM4-IO-BASE-A.  Board frame = the STEP's own frame, unchanged: PCB top face z = 0
    # (PCB z -1.25..0), +X = the port edge (HDMI0, USB-A stack, RJ45), +Y = the 40-pin header edge,
    # -X = microSD edge.  Boxes measured in FreeCAD (real solids, 2026-12-07); see boards/cm4_io_base_a.md.
    cm4=dict(
        file='cm4_io_base_a.step',
        boxes=dict(
            pcb=(-76.48, 0.12, -1.25, 8.28, 55.88, 0.0),
            header_40p=(-69.42, 50.07, -2.20, -18.84, 54.95, 9.00),   # PI1, top side
            hdmi0=(-2.52, 1.44, -2.30, 9.48, 16.44, 5.98),            # sticks out 1.2 past +X
            key1=(-9.52, 0.30, -2.95, -5.92, 9.30, 5.50),
            df40=(-54.85, 9.89, 0.0, -32.25, 47.22, 2.90),             # 2x DF40HC(3.0) receptacles
            usb_stack=(-7.80, 20.10, -2.99, 10.40, 35.10, 15.99),      # USB_HOST-2: to be desoldered
            rj45=(-10.92, 37.60, 0.0, 10.75, 53.73, 13.40),            # RJ1: to be desoldered
            tf1=(-76.94, 18.14, -3.35, -63.12, 32.59, -1.25),          # microSD, bottom side, -X edge
            h2=(2.87, 19.47, -3.56, 6.20, 35.73, -1.25),               # bottom-side FPC conn. under the USB stack (HDMI1 FFC?)
            u10=(-68.89, 3.86, -2.35, -63.95, 6.96, -1.25),
        ),
        pcb_t=1.25, w=84.8, d=55.8,
        bottom=7.95,        # deepest bottom-side part below the PCB top: the M.2 socket (6.7 tall, from its part no.); H2 3.56 in the STEP
        holes=[(x, y) for x in (-73.1, -15.1) for y in (3.5, 52.5)],         # d3.0, Pi 4 pattern 58 x 49 (M2.5)
        cm4_holes=[(x, y) for x in (-65.05, -17.05) for y in (12.15, 45.15)],  # d3.0, CM4 pattern 48 x 33
        cm4_rect=(-68.55, 8.65, -13.55, 48.65),   # CM4 module outline (55 x 40) on its holes
        cm4_stack=3.0, cm4_t=1.2,                 # DF40HC(3.0): module underside 3.0 above the PCB top
        m2_holes=[(-57.48, 29.45), (-45.48, 29.45)],   # d4.2 M.2 standoff positions (2242, 2230); M.2 on the bottom side
        # not in the STEP: footprints read from the DWG (boards/cm4_io_base_a.dwg, via the ODA converter).
        # DXF = STEP + (436.134, 224.680), no rotation (Pi + M.2 holes agree to 0.001).  x/y from the
        # footprint silkscreen; the DWG is 2D, so z is ASSUMED from typical parts (flagged 'z?').
        dwg_boxes=dict(
            usb_c=(-77.96, 40.27, 0.0, -72.33, 49.26, 3.3),        # top, -X edge, power in; z? 3.3
            fan=(-76.30, 6.64, 0.0, -68.60, 16.33, 8.5),           # top, SIP4 2.54 header; z? 8.5. Silkscreen runs to -68.11,
                                                                   #   0.44 under the CM4 outline: body taken to the CM4 edge
            ffc_15p_x=(-75.98, 17.80, 0.0, -71.13, 39.85, 2.5),    # top, -X edge, CSI/DSI 1.0 mm 15P; z? 2.5
            ffc_15p_a=(-69.34, 0.55, 0.0, -47.29, 5.40, 2.5),      # top, -Y edge, CSI/DSI; z? 2.5
            ffc_15p_b=(-40.90, 0.55, 0.0, -18.85, 5.40, 2.5),      # top, -Y edge, CSI/DSI; z? 2.5
            ffc_hdmi1=(0.36, 19.85, -3.56, 7.29, 35.35, -1.25),    # bottom, +X edge, 20P 0.5 mm FPC = H2 (STEP z)
            ffc_usb6=(-0.55, 2.63, -3.5, 7.37, 15.13, -1.25),      # bottom, +X edge (under HDMI0), 6P 1.0 mm; z? 2.25
            m2_conn=(-19.11, 18.50, -7.95, -9.82, 40.45, -1.25),   # bottom, M.2 socket 91302-..-067: 6.7 tall (part no.)
            # the DWG's CR1220 RTC holder (bottom) is NOT fitted on the real board (scan 2026-12-17): left out
        ),
        ffc_exit=dict(hdmi1=(7.29, 27.6), usb6=(7.37, 8.9)),       # FFC entry (board x, y) at the +X edge, bottom side
    ),
    # Waveshare USB HDMI Adapter, measured from 600 dpi scans 2026-12-17 (boards/make_scanned_parts.py writes the STEP).
    # Frame like the carrier's: components +Z, PCB top z = 0, PORT edge of the PCB at x = 0 (ports stick out toward +X),
    # y = 0 at the USB end.  Its y lines up with the carrier's y, so both FFCs run straight when the boards sit end to end.
    # NO mounting holes.  x/y about +/-0.15; heights from the port-side scan +/-0.3 (check with calipers); FFC heights EST.
    hdmi_ad=dict(
        file='cm4_usb_hdmi_adapter.step',
        w=55.8, d=22.95, pcb_t=1.6,
        # name: (y centre, shell width, shell bottom z, shell top z, sticks out past the PCB edge, shell depth)
        ports=dict(usb_a_1=(8.9, 12.9, 0.75, 6.4, 0.55, 9.7), usb_a_2=(27.1, 12.9, 0.75, 6.4, 0.55, 9.7),
                   hdmi=(45.8, 14.8, 0.65, 6.2, 1.65, 11.1)),
        # name: (y centre, body width, x of the back of the body, x of the mouth incl. latch, height)
        ffc=dict(ffc20=(27.7, 15.2, -18.0, -23.75, 2.3), ffc6=(9.0, 13.0, -17.3, -22.7, 2.3)),
        pin_h=0.4,      # solder bumps under the PCB, all within 12 mm of the port edge; EST (they were nearly touching the glass)
    ),
)

PANEL_ROT = ((1, -1, 0), 180.0)   # face-down, long edge along X, FPC edge at hinge


# ----------------------------------------------------------------------------
def rotz(deg, p):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return (c * p[0] - s * p[1], s * p[0] + c * p[1], p[2])


def panel_rot(p):           # 180deg about (1,-1,0): (x,y,z)->(-y,-x,-z)
    return (-p[1], -p[0], -p[2])


def xform_box(box, place):
    """place = dict(t=(x,y,z), rz=deg) or dict(t=..., panel=True)"""
    x0, y0, z0, x1, y1, z1 = box
    pts = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    out = []
    for p in pts:
        q = panel_rot(p) if place.get('panel') else rotz(place.get('rz', 0.0), p)
        out.append((q[0] + place['t'][0], q[1] + place['t'][1], q[2] + place['t'][2]))
    return (min(p[0] for p in out), min(p[1] for p in out), min(p[2] for p in out),
            max(p[0] for p in out), max(p[1] for p in out), max(p[2] for p in out))


def xform_pt(p, place):
    q = panel_rot((p[0], p[1], 0)) if place.get('panel') else rotz(place.get('rz', 0.0), (p[0], p[1], 0))
    return (q[0] + place['t'][0], q[1] + place['t'][1])


# ----------------------------------------------------------------------------
def compute(**over):
    P = copy.deepcopy(PARAMS); P.update(over)
    kb, bt, dt, pn, mb, ad = (PARTS[k] for k in ('kb', 'batt', 'detour', 'panel', 'mb', 'adapter'))
    L = dict(P=P, notes=[])
    W, F, G = P['wall'], P['floor_t'], P['gap']
    rear = P['detour_mode'] == 'rear_strip'

    # ---- footprint -----------------------------------------------------------
    inner_x = max(kb['w'] + 2 * G,
                  pn['long'] + 2 * (P['panel_gap'] + P['lid_side_margin']))
    case_x = inner_x + 2 * W
    lid_inner_y = P['fpc_bend'] + pn['short'] + P['panel_gap']
    strip_d = (dt['ymax'] - dt['ymin']) + P['detour_back_gap'] + 1.5 if rear else 0.0
    base_need_y = (P['kb_front_gap'] + 2 * kb['plate_half_d'] + P['kb_to_batt']
                   + bt['w'] + P['batt_back_gap'])
    hov = 0.0 if rear else P['hinge_back'] + P['hinge_lid_back']   # base sticks out behind the lid
    lid_y = max(lid_inner_y + 2 * W, base_need_y + 2 * W - hov)     # lid outer depth
    case_y = lid_y + hov + strip_d                             # base outer depth
    bback = lid_y + hov                                        # base back face (before any rear strip)
    hinge_y = lid_y
    hinge_ys = case_y - P['hinge_back'] - P['hinge_r'] - P['hinge_front']   # front of the hinge strip
    L.update(case_x=case_x, case_y=case_y, lid_y=lid_y, hinge_y=hinge_y, strip_d=strip_d,
             lid_inner_y=lid_inner_y, base_need_y=base_need_y, hinge_overhang=hov, hinge_ys=hinge_ys)

    # ---- battery (rot -90: board -X (barrel) -> +Y back, board +Y (connectors) -> +X) -
    batt_back = (bback - W - P['batt_back_gap'])
    bx0 = W + P['batt_side_gap']
    bz = F + P['batt_under']
    L['batt'] = dict(place=dict(t=(bx0, batt_back, bz), rz=-90.0))
    L['batt_front'] = batt_back - bt['w']
    L['batt_right'] = bx0 + bt['d']
    L['batt_top'] = bz + bt['top']
    by_, bzz = bt['barrel_axis']
    L['plug'] = dict(x=bx0 + by_, z=bz + bzz, d=P['plug_hole_d'], y_face=batt_back)

    # ---- pi placeholder --------------------------------------------------------
    px0 = case_x - W - P['pi_side_gap'] - P['pi_w']
    py0 = bback - W - P['pi_back_gap'] - P['pi_d']
    pz = F + P['pi_standoff']
    L['pi'] = dict(place=dict(t=(px0, py0, pz), rz=0.0),
                   holes=[(px0 + 3.5, py0 + 3.5), (px0 + 61.5, py0 + 3.5),
                          (px0 + 3.5, py0 + 52.5), (px0 + 61.5, py0 + 52.5)])
    L['pi_top'] = pz + P['pi_top']
    L['pi_box'] = (px0, py0, pz, px0 + P['pi_w'], py0 + P['pi_d'], pz + P['pi_top'])

    # ---- keyboard daughterboard placeholder (gap between battery and Pi) ---------
    mid_x = (L['batt_right'] + px0) / 2
    dbz = F + P['db_standoff']
    L['db_box'] = (mid_x - P['db_w'] / 2, L['batt_front'] + 2, dbz,
                   mid_x + P['db_w'] / 2, L['batt_front'] + 2 + P['db_l'], dbz + P['db_h'])

    # ---- deck height ------------------------------------------------------------
    full = (P['deck_style'] == 'full') and not rear
    if not rear:
        dz0 = max(L['batt_top'], L['pi_top'], L['db_box'][5]) + P['deck_gap']
    else:
        dz0 = F + 2.0
    dz1 = dz0 + P['deck_t']

    # ---- keyboard -------------------------------------------------------------
    kcx = case_x / 2
    kcy = W + P['kb_front_gap'] + kb['plate_half_d']
    if full:
        kz = dz1 - kb['pcb_t']            # PCB sits IN the deck cut-out, coplanar with the deck
    else:
        kz = F + P['kb_under']
    L['kb'] = dict(place=dict(t=(kcx, kcy, kz), rz=0.0))
    kb_back = kcy + kb['plate_half_d']
    L['kb_plate_bot'] = kz + kb['plate_bot']
    L['kb_plate_top'] = kz + kb['plate_bot'] + 1.5
    L['kb_cap_top'] = kz + kb['cap_top']
    holes = kb['plate_holes'] if P['kb_plate_mounts'] == 'all' else [kb['plate_holes'][i] for i in P['kb_plate_mounts']]
    L['kb_plate_screws'] = [(kcx + x, kcy + y) for x, y in holes] if full else []
    c = P['kb_cut_clear']
    L['kb_cut'] = (kcx - 104.85 - c, kcy - kb['pcb_edge'] - c, kcx + 104.85 + c, kcy + kb['pcb_edge'] + c) if full else None
    # the PCB has 4 ears (with the board-mount holes) sticking out to |y|=43.5 -> notch the deck for them
    L['kb_ear_cuts'] = [(kcx + min(sx * 92.7, sx * 98.3) - c, kcy + min(sy * 40.0, sy * 43.5) - c,
                         kcx + max(sx * 92.7, sx * 98.3) + c, kcy + max(sy * 40.0, sy * 43.5) + c)
                        for sx, sy in kb['pcb_ears']] if full else []
    # hardware for each plate screw: M2.5 spacer (deck/PCB top -> plate) + nut under the deck
    L['kb_spacer'] = dict(z0=dz1, z1=L['kb_plate_bot'], od=5.0)
    L['kb_nut'] = dict(z0=dz0 - 2.0, z1=dz0, af=5.0)

    # ---- deck outline + support posts ------------------------------------------------
    if rear:
        deck = (W + 0.3, hinge_y - W + 0.5, case_x - W - 0.3, case_y - W - 0.3)
        posts = [(W + 5, deck[1] + 4), (case_x / 2 - 40, deck[1] + 4), (case_x / 2 + 20, deck[1] + 4),
                 (case_x - W - 5, deck[1] + 4)]
    else:
        post_y = kb_back + P['kb_to_batt'] / 2
        posts = [(W + 5, post_y), (case_x * 0.28, post_y), (mid_x, post_y),
                 (case_x * 0.75, post_y), (case_x - W - 5, post_y),
                 (mid_x, batt_back - 6)]
        if py0 - L['batt_front'] > 12:
            posts.append((case_x - W - 6, (L['batt_front'] + py0) / 2 + 2))
        if full:
            deck = (W + 0.3, W + 0.3, case_x - W - 0.3, case_y - W - 0.3)
            # side posts beside the keyboard + front posts clear of the plate-screw nuts
            posts += [(W + 5, kcy - 25), (W + 5, kcy + 25), (case_x - W - 5, kcy - 25), (case_x - W - 5, kcy + 25)]
            fy = (W + L['kb_cut'][1]) / 2
            posts += [(kcx, fy, 6.0), (kcx - 88, fy, 6.0), (kcx + 88, fy, 6.0)]   # narrow strip: OD 6
        else:
            deck = (W + 0.3, kb_back + 1.0, case_x - W - 0.3, case_y - W - 0.3)
    L['deck'] = dict(rect=deck, z0=dz0, z1=dz1, posts=posts, kb_cut=L['kb_cut'], ear_cuts=L['kb_ear_cuts'],
                     kb_holes=L['kb_plate_screws'])

    dcx = case_x / 2 + P['detour_x_offset']
    dcy = case_y - W - P['detour_back_gap'] - dt['ymax']
    if not rear:   # keep the detour in front of the hinge strip
        dcy = min(dcy, hinge_ys - P['detour_back_gap'] - dt['ymax'])
    dzz = dz1 + P['detour_spacer']
    L['detour'] = dict(place=dict(t=(dcx, dcy, dzz), rz=0.0))
    L['detour_cap_top'] = dzz + dt['cap_top']
    L['enc_top'] = (dzz + P['enc_top'] + P['knob_extra']) if P['detour_top'] == 'knob' else L['detour_cap_top']
    L['detour_holes'] = [(dcx + x, dcy + y) for x, y in dt['holes']]
    sh = P['deck_cable_slot_h']
    L['deck']['slot'] = ((L['batt_right'] + 2, L['db_box'][4] + 3, px0 - 2, L['db_box'][4] + 3 + sh)
                         if not rear else None)

    # ---- base height -----------------------------------------------------------------
    under_lid = [L['kb_cap_top'], L['batt_top'], L['pi_top']]
    if not rear:
        under_lid += [L['detour_cap_top'], L['enc_top'], dz1]
    auto_h = max(under_lid) + P['lid_clear']
    base_h = P['base_h'] or auto_h
    L.update(base_h=base_h, base_h_auto=auto_h)

    # ---- lid (closed) --------------------------------------------------------------
    BZ = P['bezel_t']
    Xc = case_x / 2 + pn['long'] / 2
    Y0 = lid_y - W - P['fpc_bend']
    Z0 = base_h + BZ + pn['front']
    L['panel'] = dict(place=dict(t=(Xc, Y0, Z0), panel=True))
    a = pn['active']; m = P['bezel_win_margin']
    L['window'] = (Xc - a[3] - m, Y0 - a[2] - m, Xc - a[1] + m, Y0 - a[0] + m)
    L['panel_rect'] = (Xc - pn['long'], Y0 - pn['short'], Xc, Y0)
    board_bot = Z0 + P['modos_gap_below']

    # mb: against the lid's right wall, parts up (toward the lid back), USB-C + buttons face +X
    mbx0 = case_x - W - 0.3 - mb['right']
    mby0 = (Y0 - pn['short'] / 2) - 36.5
    L['mb'] = dict(place=dict(t=(mbx0, mby0, board_bot), rz=0.0))
    L['mb_holes'] = [(mbx0 + x, mby0 + y) for x, y in mb['holes']]
    L['mb_box'] = (mbx0 - 3.5, mby0 - 3.5, board_bot, mbx0 + mb['right'], mby0 + 76.5, board_bot + mb['top'])
    mb_pcb_top = board_bot + mb['t']
    u = mb['usb']; uy, uz = P['usb_cut']
    ucy, ucz = mby0 + (u[1] + u[4]) / 2, board_bot + (u[2] + u[5]) / 2
    L['usb_cut'] = (ucy - uy / 2, ucz - uz / 2, ucy + uy / 2, ucz + uz / 2)   # on the right wall (y0,z0,y1,z1)
    # adapter: left of mb, near the hinge where the folded FPC tail lands
    adx = mbx0 - 3.5 - 8.0 - 59.0 / 2 - 170.5
    ady = (Y0 - 45.0) + 73.45
    L['adapter'] = dict(place=dict(t=(adx, ady, board_bot + ad['bottom']), rz=0.0))
    ad_box = xform_box(ad['boxes']['pcb'], L['adapter']['place'])
    L['adapter_box'] = ad_box
    ad_top = board_bot + ad['bottom'] + ad['top']
    inner_top = max(L['mb_box'][5], ad_top) + P['lid_top_clear']
    lid_top = inner_top + P['lid_back_t']
    L.update(lid_z0=base_h, lid_shell_z0=base_h + BZ, lid_inner_top=inner_top, lid_top=lid_top,
             lid_h=lid_top - base_h, board_bot=board_bot, mb_pcb_top=mb_pcb_top)

    # lid bosses
    bx_l = W + (P['lid_side_margin'] + P['panel_gap']) / 2
    bx_r = case_x - bx_l
    L['bezel_screws'] = [(x, y) for x in (bx_l, bx_r) for y in (W + 8, lid_y / 2, lid_y - W - 8)
                         if not (x == bx_r and L['mb_box'][1] - 4 < y < L['mb_box'][4] + 4)]   # mb owns that edge
    pr = L['panel_rect']
    L['panel_pads'] = [(pr[0] + 8, pr[1] + 8), (pr[2] - 8, pr[1] + 8), (pr[0] + 8, pr[3] - 8),
                       (pr[2] - 8, pr[3] - 8), ((pr[0] + pr[2]) / 2 - 40, pr[1] + 8)]
    bm = P['btn_cut_margin']; bb = mb['buttons']
    # press the side buttons from the +X side: open the strip between button bodies and the wall
    L['btn_cut'] = (mbx0 + bb[0] + 0.5, mby0 + bb[1] - bm, case_x - W, mby0 + bb[3] + bm)
    lb_ = mb['boxes']['leds']
    L['led_cut'] = (mbx0 + lb_[0] - 0.6, mby0 + lb_[1] - 0.6, mbx0 + lb_[3] + 0.6, mby0 + lb_[4] + 0.6)
    L['adapter_guides'] = [(ad_box[0] - 1.5, ad_box[1] - 1.5), (ad_box[3] + 1.5, ad_box[1] - 1.5),
                           (ad_box[0] - 1.5, ad_box[4] + 1.5), (ad_box[3] + 1.5, ad_box[4] + 1.5)]

    # ---- hinge (reference-body style) ----------------------------------------------
    hr = P['hinge_r']
    ay, az = case_y - P['hinge_back'], base_h - hr
    L['hinge_axis'] = (ay, az)
    hinges, H = [], None
    if not rear:
        p, kw, g, n = P['hinge_pitch'], P['hinge_kb'], P['hinge_gap'], P['hinge_n']
        base_k, lid_k = [], []
        for i in range(n):
            base_k.append((i * p, i * p + kw))
            if i < n - 1:
                lid_k.append((i * p + kw + g, (i + 1) * p - g))
        sx0 = (n - 1) * p + kw + g                       # spine starts here
        pin1 = sx0 + P['hinge_pin_into_spine']
        m = lambda t: (case_x - t[1], case_x - t[0])      # mirror to the right end
        H = dict(axis=(ay, az), r=hr, rc=P['hinge_rc'], ys=hinge_ys, z_bar=az - hr,
                 base_k=base_k + [m(t) for t in base_k], lid_k=lid_k + [m(t) for t in lid_k],
                 spine=(sx0, case_x - sx0), pins=[(0.0, pin1, 0.0), (case_x - pin1, case_x, case_x)],
                 bore=(pin1 + 1.0, case_x - pin1 - 1.0), lid_back=lid_y, bezel_back=hinge_ys)
        for side in (0, 1):
            ks = sorted([(x0, x1, 'base') for x0, x1 in H['base_k']] + [(x0, x1, 'lid') for x0, x1 in H['lid_k']])
            ks = [k for k in ks if (k[0] < case_x / 2) == (side == 0)]
            hinges.append(ks)
    L['hinge'] = H
    L['hinges'] = hinges
    L['bezel_back'] = H['bezel_back'] if H else lid_y

    # ---- base bosses ----------------------------------------------------------------
    bosses = []   # dict(x,y,z0,z1,od,kind,thread)
    if P['kb_pcb_mounts'] and not full:
        for (hx, hy) in kb['pcb_notch_holes']:
            bosses.append(dict(kind='kb_pcb', x=kcx + hx, y=kcy + hy, z0=F, z1=kz, od=6.0, thread='M2.5'))
    hdr = bt['boxes']['header_2x9']
    for (hx, hy) in bt['holes']:
        x, y = xform_pt((hx, hy), L['batt']['place'])
        b = dict(kind='batt', x=x, y=y, z0=F, z1=bz, od=P['batt_boss_od'], thread='M2.5')
        # D-cut a boss that would hit the downward 2x9 header (board x>=21.4 -> assembly Y<=...)
        if hdr[1] - 0.5 < hy < hdr[4] + 0.5 and hx < hdr[0] < hx + b['od'] / 2:
            b['clip_ymin'] = batt_back - (hdr[0] - 0.2)      # keep only Y >= this
        bosses.append(b)
    for (x, y) in L['pi']['holes']:
        bosses.append(dict(kind='pi', x=x, y=y, z0=F, z1=pz, od=6.0, thread='M2.5'))
    for p in posts:
        bosses.append(dict(kind='deck', x=p[0], y=p[1], z0=F, z1=dz0, od=p[2] if len(p) > 2 else P['deck_post_od'],
                           thread='M2.5'))
    L['deck']['posts'] = [p[:2] for p in posts]
    x0_, y0_, _, x1_, y1_, _ = L['db_box']
    for (x, y) in ((x0_ + 3, y0_ + 3), (x1_ - 3, y1_ - 3)):
        bosses.append(dict(kind='db', x=x, y=y, z0=F, z1=dbz, od=5.0, thread='M2'))
    L['bosses'] = bosses

    # lid bosses (hang down from lid back; nut at the free end)
    lb = []
    for (x, y) in L['bezel_screws']:
        lb.append(dict(kind='bezel', x=x, y=y, z0=base_h + BZ, z1=inner_top, od=P['boss_od_m2'], thread='M2', nut_at='z0'))
    for (x, y) in L['mb_holes']:
        lb.append(dict(kind='mb', x=x, y=y, z0=mb_pcb_top, z1=inner_top, od=5.5, thread='M2', nut_at='z0'))
    for (x, y) in L['panel_pads']:
        lb.append(dict(kind='pad', x=x, y=y, z0=Z0 + 0.3, z1=inner_top, od=5.0, thread=None))
    for (x, y) in L['adapter_guides']:
        lb.append(dict(kind='guide', x=x, y=y, z0=board_bot - 0.5, z1=inner_top, od=2.5, thread=None))
    L['lid_bosses'] = lb
    return L


def frame_pieces(outer, hole):
    """rectangle minus an inner rectangle -> 4 rectangles (x0,y0,x1,y1)"""
    x0, y0, x1, y1 = outer
    if not hole:
        return [outer]
    a, b, c, d = hole
    return [(x0, y0, x1, b), (x0, d, x1, y1), (x0, b, a, d), (c, b, x1, d)]


def rect_subtract(pieces, hole):
    out = []
    a, b, c, d = hole
    for (x0, y0, x1, y1) in pieces:
        if a >= x1 or c <= x0 or b >= y1 or d <= y0:
            out.append((x0, y0, x1, y1)); continue
        if y0 < b: out.append((x0, y0, x1, b))
        if d < y1: out.append((x0, d, x1, y1))
        yb, yt = max(y0, b), min(y1, d)
        if x0 < a: out.append((x0, yb, a, yt))
        if c < x1: out.append((c, yb, x1, yt))
    return out


def deck_pieces(L):
    p = frame_pieces(L['deck']['rect'], L['deck']['kb_cut'])
    for e in L['deck'].get('ear_cuts', []):
        p = rect_subtract(p, e)
    return p


def bezel_pieces(L):
    return frame_pieces((0, 0, L['case_x'], L['bezel_back']), L['window'])


def insert(P, thread):
    return P['insert_m25'] if thread == 'M2.5' else P['insert_m2']


def hardware(L):
    """bought parts that aren't in any STEP: list of dict(name, kind='cyl'|'box', ...)"""
    hw = []
    d = L['deck']
    for (x, y) in L['detour_holes']:
        hw.append(dict(name='M2 spacer (detour)', kind='cyl', x=x, y=y, z0=d['z1'],
                       z1=L['detour']['place']['t'][2], r=1.75))
    sp, nt = L['kb_spacer'], L['kb_nut']
    for (x, y) in L['kb_plate_screws']:
        hw.append(dict(name='M2.5 spacer (kb plate)', kind='cyl', x=x, y=y, z0=sp['z0'], z1=sp['z1'], r=sp['od'] / 2))
        a = nt['af'] / 2
        hw.append(dict(name='M2.5 nut (kb plate)', kind='box', box=(x - a, y - a * 1.155, nt['z0'], x + a, y + a * 1.155, nt['z1'])))
    return hw


def describe(L):
    P = L['P']
    return (f"mode={P['detour_mode']}/{P['deck_style']}/{P['detour_top']}  case {L['case_x']:.1f} x {L['case_y']:.1f} (lid {L['lid_y']:.1f} deep)  "
            f"base_h {L['base_h']:.1f}  lid_h {L['lid_h']:.1f}  closed total {L['base_h'] + L['lid_h']:.1f}")


if __name__ == '__main__':
    for kw in (dict(), dict(deck_style='partial'), dict(detour_mode='rear_strip')):
        print(describe(compute(**kw)))
