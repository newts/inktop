# Inktop

An e-ink laptop: 10.3" e-ink panel (Modos board) in the lid, with a plate-mounted keyboard, a 4×18650 battery board and a Pi in a printed wedge case. The case shell is my own design (base + lid with hinge). The CAD scripts add the mounts, cut-outs, deck and bezel to it.

## Open in FreeCAD
- `cad/inktop_cm4.FCStd`: round 4 on the `cm4-carrier` branch, with the CM4 carrier under the deck and the deck's right-side flange. Builds on this branch write this file (`DOC_NAME` in `build_case.py`).
- `cad/inktop_pi4_round3.FCStd`: the round 3 assembly (Pi 4), kept as the reference. `cad/inktop.FCStd` is the same round 3 file and is no longer rebuilt on this branch.

## Layout
| path | what |
|---|---|
| `cad/build_case.py` | builds everything: parameters at the top, `run()` builds, exports and checks |
| `cad/check_case.py` | clash check and lid-opening sweep (`run()` calls it) |
| `cad/parts.py` | board and part dimensions (`PARTS`) |
| `cad/inktop_cm4.FCStd` | round 4 assembly, rewritten by each build on this branch (`host='cm4'`) |
| `cad/inktop_pi4_round3.FCStd`, `cad/inktop.FCStd` | round 3 assembly (Pi 4), the reference; `host='pi4'` rebuilds that layout |
| `cad/claude_bridge.FCMacro` | run once per FreeCAD session so builds dropped into `cad/bridge/in/` run live in the GUI |
| `cad/source/` | my original case shells (`base_shell.step`, `lid_shell.step`), scale 1 |
| `cad/boards/` | STEP models of the boards: keyboard (syndrome), battery, detour, panel, Modos, mega adapter, Waveshare CM4-IO-BASE-A (STEP + DWG; `cm4_io_base_a.md` has every part position, from both files) |
| `tools/step_bbox.py` | part bounding boxes from a STEP, no FreeCAD needed |
| `CLAUDE.md`, `.claude/commands/` | notes for Claude; `/cm4-carrier` is the round 4 task |
| `cad/out/` | build output: STEP/STL/DXF, report, clash list (not in git) |
| `keyboard/` | KLE layout, plate DXF/SVG, key switch model |
| `releases/2026-11-28-fittest/` | the files printed and laser-cut for the round 3 fit test (fit confirmed); read its README for print settings |
| `docs/design-history.md` | design notes and decisions, rounds 1–4 |
| `archive/` | superseded round 1 (3MF shells) and round 2 (generated-case scripts) |

## Build
From `cad/`:
```
freecadcmd -c "import sys; sys.path.insert(0,'.'); import build_case as W; W.run()"
```
Or in the FreeCAD GUI with the bridge macro running. Board STEPs are cached as BREP in `cad/.brep_cache/`; delete it to force a re-read.

## Hardware BOM
**Ordered from McMaster on 2026-12-07.** This is the hardware for the round 4 design (CM4 carrier, steel deck and bezel). Some of it isn't in the CAD yet: see "CAD changes this hardware needs" below. Boards, cells, the panel, and the printed and lasered parts aren't listed.

The rules: as few types as possible, Torx drive, 90° countersunk flat heads everywhere (they look industrial, and they sit flush on the deck and bezel), and one length per thread size.

### What was ordered
| McMaster | part | qty ordered | used | where |
|---|---|---|---|---|
| 94180A321 | M2.5 tapered brass heat-set insert, 3.4 mm installed length | 1 pack of 100 | 21 | deck supports 12, bezel 5, battery board 4 |
| 94180A307 | M2 tapered brass heat-set insert, 2.9 mm installed length | 1 pack of 100 | 11 | Detour 4, Modos 3, switch board 4 |
| 92703A157 | M2.5 × 5 Torx flat head, 90°, 18-8 stainless (T8) | 1 pack of 100 | 37 + adapter | deck 12, bezel 5, battery board 4, keyboard plate 8 (top 4, bottom 4), CM4 carrier 8 (4 through the deck, 4 through the board), plus the flange adapter board |
| 92703A145 | M2 × 6 Torx Plus flat head, 90°, 18-8 stainless (T6 / IP6) | 1 pack of 100 | 11 | Detour 4, Modos 3, switch board 4 |
| 95947A001 | M2.5 F-F hex standoff, 4.5 mm hex, 6 mm, aluminium | 3 | 2 | keyboard plate, front pair |
| 95947A005 | M2.5 F-F hex standoff, 4.5 mm hex, 10 mm, aluminium | 5 | 4 | CM4 carrier, hung under the deck |
| 95947A007 | M2.5 F-F hex standoff, 4.5 mm hex, 12 mm, aluminium | 3 | 2 | keyboard plate, back pair |
| 2739A37 | 90° fluteless (zero-flute) countersink, HSS, for 5/32"–13/32" holes | 1 | | the steel deck and bezel |

Already on hand: **M3 × 40** screws for the two hinge pins (they go in the Ø3.05 bores; use a nut or threadlocker to keep them in), and some M2.5 × 5 DIN 965 A2 (Phillips) countersunk as backup.

Not bought: Kapton tape, VHB tape, rubber feet. The daughterboard has no mounts now; it gets taped in wherever it fits.

### Stack-ups (why these lengths work)
- **Deck and bezel (1.5 mm steel):** an M2.5 × 5 flat head leaves 3.5 mm of thread below the sheet, which goes into the 3.4 mm insert and on into the 4 mm relief hole under it.
- **Battery board (1.6 PCB):** about 3.4 mm into the insert. The head sits about 1 mm proud on the plain PCB hole, which is fine for this load.
- **Keyboard front standoffs (6 mm):** the top screw goes 3.5 mm in through the 1.5 mm plate, and the bottom screw about 1.5 mm through the floor. That's 5 mm of a 6 mm standoff, so they don't meet. The standoff sits about 0.2 mm into a pocket in the floor where the 1.8 mm boss used to be, so **the plate height doesn't change**. Normal-profile caps still fit.
- **Keyboard back standoffs (12 mm):** plenty of room.
- **CM4 carrier (10 mm standoffs):** the carrier hangs upside down, with the CM4 facing the deck. The 40-pin header stays (9.0 mm tall; it may get used for low-battery GPIO), and it sets the gap. Screws: 3.5 mm in from the deck and about 3.75 mm in through the 1.25 mm carrier, so 7.25 mm of 10 mm.
  - **Heatsink block:** 10 − 4.2 (CM4 on its 3 mm connector stack) − ~1.2 (gap pad, squeezed from 1.5) ≈ **4.6 mm** of copper or aluminium. Machine it to the number the build reports.
- **M2 boards:** M2 × 6 through 1.6 (Detour, switch board) or 0.88 (Modos) runs past the 2.9 mm insert into the relief hole. That's fine as long as every M2 insert has a relief.

### CAD changes this hardware needs
Not done yet. These need a FreeCAD session (see `.claude/commands/cm4-carrier.md` for the CM4 part).
- **Insert pockets to McMaster's tapered inserts:** M2.5 Ø3.86 (#24 drill), 8° taper, at least 4.4 deep; M2 Ø3.0, at least 3.9 deep. Keep the 4 mm relief holes. (`insert_m25`, `insert_m2`; the taper is new.)
- **Bezel to M2.5:** lid bezel inserts M2 → M2.5 (the 6.0 mm OD bosses take it), and bezel holes Ø2.2 → Ø2.7.
- **Keyboard plate:** a 90° countersink on the bottom face in place of the Ø5.2 counterbore. Front standoffs 4 → 6 mm with a 0.2 mm floor pocket. Check that the floor is thick enough there (it's only 2.0 inside the hex recesses).
- **CM4:** hang the carrier on 10 mm standoffs at the four Pi-pattern holes, with 4 countersunk holes in the deck. Remove the Pi bosses and inserts.
- **Switch board:** 4 M2 insert bosses for its 46.7 × 16.6 hole pattern.
- **Daughterboard:** remove its 2 bosses.
- `deck_t` and `bezel_t` → 1.5.

### Steel deck and bezel notes
- **Thickness: 1.5 mm (16 ga).** The deck's top stays flush with the wall tops whatever the thickness; a thinner sheet only raises its underside. Don't go below 1.5 mm: the M2.5 countersink is about 1.0 mm deep (Ø4.7) and needs a land under it.
- **Insulation (it's conductive):** Kapton on the deck's underside over the battery board and the CM4 carrier. On the bezel's back, a strip along the panel's FPC edge, over the two driver chips on the glass ledge and the FPC fold.
- **Finish:** raw mild steel rusts, especially outdoors. Clear-coat or oil it to keep the raw look, or cut it from stainless (304) instead.
- Weight: about 0.4 kg for the deck and 0.2 kg for the bezel (rough, from the outlines).

### FR4 alternative (not the plan)
The same countersunk screws work in 1.6 mm FR4 (`deck_t` / `bezel_t` at the 1.6 default). Skip the Kapton and the finish. FR4 in a sheet this size was the hard part to source.

### Tools
| tool | for | notes |
|---|---|---|
| 90° zero-flute countersink (McMaster 2739A37) | the steel deck and bezel | must be **90°** to match metric flat heads (82° is imperial, 100° is aircraft). Zero-flute chatters much less in thin sheet than 3-flute |
| Drill press with depth stop | the same | a hand drill won't give even depths |
| Cutting oil | the same | |
| Deburring tool | back side of the countersunk holes, laser edges | |
| Soldering iron with heat-set insert tips (M2, M2.5) | inserts | ~200–220 °C in PLA, hotter for PETG/ASA |
| T6 and T8 Torx drivers | assembly | Torx bits fit the Torx Plus M2 heads |

## Assembly notes

### Countersinking the steel deck and bezel
Do this after laser cutting, before any finish or Kapton. All the holes are M2.5 (Ø2.7): 16 in the deck (12 supports + 4 CM4) and 5 in the bezel.
1. Laser-cut a test coupon from the same sheet with a few Ø2.7 holes.
2. Put the zero-flute countersink in the drill press. Run it slow (a few hundred rpm) with cutting oil. Clamp the work down; don't hold it by hand. The laser holes guide the cutter.
3. On the coupon, set the depth stop until an M2.5 × 5 flat head sits flush or a hair under (about 1.0 mm deep, Ø4.7 at the surface).
4. Cut all the holes at that setting. Check each with a screw as you go.
5. Deburr the back side of each hole.
6. Then apply the finish (clear coat or oil), then the Kapton.

Don't dimple instead. Dimple dies are for thin sheet (about 1 mm or less), most are 100°, and at 1.5 mm steel they need a press. The cone would also stick out under the deck into the supports.

## Status
- Round 3 fit test: everything fitted as measured (2026-12-01).
- Round 4 (branch `cm4-carrier`): CM4 carrier hung under the deck, USB HDMI Adapter on a one-bend right-side deck flange. Open points are in `docs/design-history.md`.
- Next: measure the USB HDMI Adapter and the heatsink, lid-to-base cabling and the panel FPC fold, power switch, light pipe for the battery LEDs.
