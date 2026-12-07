# Inktop

An e-ink laptop: 10.3" e-ink panel (Modos board) in the lid, with a plate-mounted keyboard, a 4×18650 battery board and a Pi in a printed wedge case. The case shell is my own design (base + lid with hinge). The CAD scripts add the mounts, cut-outs, deck and bezel to it.

## Open in FreeCAD
`cad/inktop.FCStd`: the full assembly, with the case parts, boards, deck and bezel placed.

## Layout
| path | what |
|---|---|
| `cad/build_case.py` | builds everything: parameters at the top, `run()` builds, exports and checks |
| `cad/check_case.py` | clash check and lid-opening sweep (`run()` calls it) |
| `cad/parts.py` | board and part dimensions (`PARTS`) |
| `cad/inktop.FCStd` | the assembly, rewritten by each build |
| `cad/claude_bridge.FCMacro` | run once per FreeCAD session so builds dropped into `cad/bridge/in/` run live in the GUI |
| `cad/source/` | my original case shells (`base_shell.step`, `lid_shell.step`), scale 1 |
| `cad/boards/` | STEP models of the boards: keyboard (syndrome), battery, detour, panel, Modos, mega adapter, Waveshare CM4-IO-BASE-A (STEP + DWG, notes in `cm4_io_base_a.md`) |
| `tools/step_bbox.py` | part bounding boxes from a STEP, no FreeCAD needed |
| `CLAUDE.md`, `.claude/commands/` | notes for Claude; `/cm4-carrier` is the round 4 task |
| `cad/out/` | build output: STEP/STL/DXF, report, clash list (not in git) |
| `keyboard/` | KLE layout, plate DXF/SVG, key switch model |
| `releases/2026-11-28-fittest/` | the files printed and laser-cut for the round 3 fit test (fit confirmed); read its README for print settings |
| `docs/design-history.md` | design notes and decisions, rounds 1–3 |
| `archive/` | superseded round 1 (3MF shells) and round 2 (generated-case scripts) |

## Build
From `cad/`:
```
freecadcmd -c "import sys; sys.path.insert(0,'.'); import build_case as W; W.run()"
```
Or in the FreeCAD GUI with the bridge macro running. Board STEPs are cached as BREP in `cad/.brep_cache/`; delete it to force a re-read.

## Hardware BOM
Fasteners and small parts for one build, counted from `cad/build_case.py` as of the round 3 fit test. **The plan is a steel deck and steel bezel, 1.5 mm (16 ga)**, laser-cut from `deck_plate.dxf` and `bezel.dxf`. FR4 notes are kept below as the alternative. Boards, cells and the panel are not listed.

Screw lengths come from the stack-up (sheet or PCB thickness + insert depth). Each insert pocket has a 4 mm relief hole under it, so 1 mm longer still works, but shorter won't hold.

### Heat-set inserts
Pockets: **M2.5 Ø3.6 × 4.5 deep**, **M2 Ø3.2 × 3.5 deep** (`insert_m25` / `insert_m2`). **Not tested with real inserts yet**: the round 3 fit test only checked hole alignment and clearances. Choose the inserts, then set `insert_m25` / `insert_m2` to their datasheet hole. McMaster's tapered brass inserts are 94180A307 (M2, 2.9 long, 3.0 hole) and 94180A321 (M2.5, 3.4 installed length; check its hole on the product page). The CNC Kitchen / Ruthex style M2 (3.0 long, 3.2 hole) already matches the M2 pocket; their M2.5 wants a 4.0 hole, which would leave the Pi bosses (6.0 OD) with only 1.0 mm of wall.

| insert | where | qty |
|---|---|---|
| M2.5 | base: battery board 4, Pi 4, deck supports 12 (10 wall ribs/tabs + 2 back-row posts) | 20 |
| M2 | base: detour 4, daughterboard 2 | 6 |
| M2 | lid: bezel 5, Modos board 3 | 8 |
| | **total** | **20 × M2.5, 14 × M2** |

### Screws
| screw | where | qty | notes |
|---|---|---|---|
| M2.5 × 6 pan or socket head | battery board → inserts | 4 | 1.6 PCB |
| M2.5 × 6 pan or socket head | Pi 4 → inserts | 4 | 1.4 PCB on 3 mm printed bosses |
| **M2.5 × 6 countersunk 90°** (DIN 965 / ISO 10642) | steel deck → supports | 12 | only ~1.3 mm between the deck and the bezel when closed, so heads must be flush. Countersink the 12 deck holes (see Assembly notes) |
| **M2 × 5 countersunk 90°** (DIN 965 / ISO 10642) | steel bezel → lid inserts | 5 | the heads face the deck when the lid is closed, so flush again. Countersink the 5 bezel holes |
| M2 × 4 low or pan head | Modos board → lid inserts, from the panel side | 3 | 0.88 PCB. Head must stay under 2.5 mm (the gap to the panel back). Fit the board before the panel |
| M2 × 5 pan head | detour → inserts | 4 | 1.6 PCB |
| M2 × 5 pan head | daughterboard → inserts | 2 | placeholder, position on hold |
| M2.5 × 4 pan or button head | keyboard plate, top screws into the standoffs | 4 | 1.5 plate |
| M2.5 × 5 **button head** (ISO 7380) | keyboard standoffs, from under the case | 4 | floor counterbore is Ø5.2 × 2.2, and a socket head (2.5 tall) would stand proud. Check the front pair on the print: the 4 mm front standoffs take a screw from both ends, so the two can't meet in the middle. M2.5 × 3/4 may be needed there |

### Standoffs, pins, other
| part | qty | notes |
|---|---|---|
| M2.5 F-F hex standoff, 5 mm AF, **4 mm** | 2 | keyboard plate, front middle holes |
| M2.5 F-F hex standoff, 5 mm AF, **12 mm** | 2 | keyboard plate, back middle holes |
| Ø3 mm steel dowel pin, ~35–40 mm | 2 | hinge, in Ø3.05 bores. Measure the bore depth on the print before buying. An M3 screw works too, a tight fit |
| Polyimide (Kapton) tape or film, ~0.05–0.1 mm | 1 roll | insulation for the steel parts (see steel notes) |
| VHB / double-sided foam tape | small piece | mega adapter (it has no mounting holes) |
| Rubber feet, ~10 mm stick-on | 4 | optional, not modelled |

### Steel deck and bezel notes
- **Thickness: 1.5 mm (16 ga).** The deck's top stays flush with the wall tops whatever the thickness; a thinner sheet only raises its underside. The bezel pocket is cut `bezel_t` deep. Set `deck_t=1.5` and `bezel_t=1.5` in `cad/build_case.py` and rebuild so the pocket and stack match. The 0.1 mm difference from 1.6 doesn't change any screw length.
- **Countersinks:** use a 90° countersink after laser-cutting. In 1.5 mm steel the M2.5 countersink is ~1.0 deep (Ø4.7) and the M2 one ~0.8 deep (Ø3.8), which leaves a land under each. Don't go below **1.5 mm for the deck** or **1.2 mm for the bezel**: thinner and the countersink cuts through to a knife edge. Below that, dimple the holes or find wafer-head screws and check them against the ~1.3 mm closed gap.
- **Insulation (it's conductive now):**
  - Deck underside: Kapton over the battery board and the Pi. The deck clears the cells by only ~1.7 mm.
  - Bezel back: a strip along the panel's FPC edge, over the two driver chips on the glass ledge and the FPC fold.
- **Finish:** raw mild steel rusts, especially outdoors. Clear-coat or oil it to keep the raw look, or cut it from stainless (304) instead.
- Weight: about 0.4 kg for the deck and 0.2 kg for the bezel in 1.5 mm steel (rough, from the outlines).

### FR4 alternative (not the plan)
The same countersunk screws work in 1.6 mm FR4 (`deck_t` / `bezel_t` at the 1.6 default). Skip the Kapton and the finish. FR4 in a sheet this size was the hard part to source.

### Buy extras
- The keyboard plate has 8 more mount holes (inner and outer pairs) for tuning the flex. They need other standoff lengths: `cad/out/report.md` lists the length for each hole after a build. A small M2.5 standoff kit (3–20 mm) covers them.
- M2.5 screws at 3, 4, 5, 6 and 8 mm and M2 at 4, 5 and 6 mm, in both pan and countersunk heads, cost little and save a reorder when a stack-up comes out different on the print.

### Not counted yet (on hold or to do)
Power switch, battery LED light pipe, Pi port cut-outs, the daughterboard's final position and USB, and lid-to-base cabling (FPC/HDMI/USB ribbon kits, cable clips). Their fasteners get added when they're designed.

### Final parts list (steel build)
One line per part to buy or make. "Buy" adds spares for the small parts that get lost or stripped.

| # | part | qty | buy |
|---|---|---|---|
| 1 | Deck plate, 1.5 mm steel, laser-cut from `deck_plate.dxf` (~272 × 187), 12 holes countersunk for M2.5 | 1 | 1 |
| 2 | Bezel, 1.5 mm steel, laser-cut from `bezel.dxf` (~269 × 186), 5 holes countersunk for M2 | 1 | 1 |
| 3 | Heat-set insert, M2.5 (pocket to match the chosen insert) | 20 | 25 |
| 4 | Heat-set insert, M2 (pocket to match the chosen insert) | 14 | 20 |
| 5 | Screw M2.5 × 6, countersunk 90° | 12 | 15 |
| 6 | Screw M2.5 × 6, pan or socket head | 8 | 10 |
| 7 | Screw M2.5 × 5, button head (ISO 7380) | 4 | 6 |
| 8 | Screw M2.5 × 4, pan or button head | 4 | 6 |
| 9 | Screw M2.5 × 3, button head (front keyboard standoffs, if the ×5 meets the top screw) | 0 | 4 |
| 10 | Screw M2 × 5, countersunk 90° | 5 | 8 |
| 11 | Screw M2 × 5, pan head | 6 | 8 |
| 12 | Screw M2 × 4, low or pan head (≤ 2.5 head height) | 3 | 5 |
| 13 | Standoff M2.5 F-F hex, 5 mm AF, 4 mm | 2 | 4 |
| 14 | Standoff M2.5 F-F hex, 5 mm AF, 12 mm | 2 | 4 |
| 15 | Dowel pin Ø3 × ~35–40 mm, steel (or M3 screw) | 2 | 2 |
| 16 | Polyimide (Kapton) tape/film, 0.05–0.1 mm | 1 roll | 1 |
| 17 | VHB / double-sided foam tape | small piece | 1 |
| 18 | Rubber feet, ~10 mm stick-on (optional) | 4 | 4 |

### Tools
| tool | for | notes |
|---|---|---|
| 90° **zero-flute (cross-hole) countersink**, ~6 mm (1/4") body, HSS or cobalt | countersinking the steel deck and bezel | must be **90°** to match metric flat heads (82° is imperial, 100° is aircraft). Zero-flute chatters much less in thin sheet than 3-flute. A spare is cheap. The common #1 size (cuts about 5/32" to 13/32", i.e. 4 to 10 mm) is right for the M2.5 countersinks (Ø4.7) but at its lower limit for the M2 ones (Ø3.8): test on the coupon |
| Drill press with depth stop | the same | a hand drill won't give even depths |
| Cutting oil | the same | |
| Deburring tool | back side of the countersunk holes, laser edges | |
| Soldering iron with heat-set insert tips (M2, M2.5) | inserts | ~200–220 °C in PLA, hotter for PETG/ASA |
| Hex/Phillips drivers for M2 and M2.5 | assembly | |

Optional: a microstop countersink cage gives very repeatable depth, but most of its cutters are 100°, so you'd have to find a 90° one.

## Assembly notes

### Countersinking the steel deck and bezel
Do this after laser cutting, before any finish or Kapton. There are 12 holes in the deck (M2.5, Ø2.7) and 5 in the bezel (M2, Ø2.2).
1. Laser-cut a test coupon from the same sheet with two Ø2.7 and two Ø2.2 holes.
2. Put the zero-flute countersink in the drill press. Run it slow (a few hundred rpm) with cutting oil. Clamp the work down; don't hold it by hand. The laser holes guide the cutter.
3. On the coupon, set the depth stop until an M2.5 × 6 countersunk screw sits flush or a hair under (about 1.0 mm deep, Ø4.7 at the surface). Note the setting. Repeat for M2 (about 0.8 mm deep, Ø3.8).
4. Cut all the holes at those settings. Check each with a screw as you go.
5. Deburr the back side of each hole.
6. Then apply the finish (clear coat or oil), then the Kapton (deck underside over the battery and Pi; bezel back along the panel FPC edge).

Don't dimple instead. Dimple dies are for thin sheet (about 1 mm or less), most are 100°, and at 1.5 mm steel they need a press. The cone would also stick out under the deck into the supports.

## Status
- Round 3 fit test: everything fitted as measured (2026-12-01).
- Next: lid-to-base cabling and the panel FPC fold, Pi port cut-outs, daughterboard spot and USB, power switch, light pipe for the battery LEDs.
