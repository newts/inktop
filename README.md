# Inktop

An e-ink laptop: 10.3" e-ink panel (Modos board) in the lid, with a plate-mounted keyboard, a 4×18650 battery board and a Pi in a printed wedge case. The case shell is my own design (base + lid with hinge). The CAD scripts add the mounts, cut-outs, deck and bezel to it.

## Open in FreeCAD
- `cad/inktop_cm4.FCStd`: round 4 on the `cm4-carrier` branch, with the CM4 carrier on floor posts under the deck and the deck's right-side flange. Builds on this branch write this file (`DOC_NAME` in `build_case.py`).
- Older rounds are in git history, last present in commit `12a8ad9`: `cad/inktop_pi4_round3.FCStd` (round 3, Pi 4) and `archive/` (rounds 1 and 2). Get one back with `git checkout 12a8ad9 -- <path>`.

## Layout
| path | what |
|---|---|
| `cad/build_case.py` | builds everything: parameters at the top, `run()` builds, exports and checks |
| `cad/check_case.py` | clash check and lid-opening sweep (`run()` calls it) |
| `cad/power_pipe.py` | the power button and its LED pipe in the deck |
| `cad/make_fab.py` | after a build: `bambu_lightpipe_holder.3mf` and `bambu_power_holder.3mf` (two holders on a plate each), `lightpipe_slot_coupon.dxf` and `power_slot_coupon.dxf` (laser them from scrap of the deck's sheet to try the snaps), all in `cad/out/` |
| `cad/bottom_diagram.py` | `cad/out/bottom_hardware.pdf`: every screw, insert and hex standoff in the case bottom, with positions; written by each build |
| `cad/stl_binary.py` | writes the STLs as binary, about a fifth of the size of FreeCAD's text ones |
| `cad/parts.py` | board and part dimensions (`PARTS`) |
| `cad/inktop_cm4.FCStd` | round 4 assembly, rewritten by each build on this branch (`host='cm4'`) |
| `cad/claude_bridge.FCMacro` | run once per FreeCAD session so builds dropped into `cad/bridge/in/` run live in the GUI |
| `cad/source/` | my original case shells (`base_shell.step`, `lid_shell.step`), scale 1 |
| `cad/boards/` | STEP models of the boards: keyboard (syndrome), battery, detour, panel, Modos, mega adapter, Waveshare CM4-IO-BASE-A (STEP + DWG; `cm4_io_base_a.md` has every part position, from both files) |
| `tools/step_bbox.py` | part bounding boxes from a STEP, no FreeCAD needed |
| `HANDOFF.md` | current task list for the next CAD session |
| `CLAUDE.md`, `.claude/commands/` | notes for Claude; `/cm4-carrier` is the round 4 task |
| `cad/out/` | build output: STEP/STL/DXF, report, clash list (in git, from the last checked build) |
| `keyboard/` | KLE layout, plate DXF/SVG, key switch model |
| `releases/2026-11-28-fittest/` | the files printed and laser-cut for the round 3 fit test (fit confirmed); read its README for print settings |
| `docs/design-history.md` | design notes and decisions, rounds 1–4 |

## Build
From `cad/`:
```
freecadcmd -c "import sys; sys.path.insert(0,'.'); import build_case as W; W.run()"
```
Or in the FreeCAD GUI with the bridge macro running. Board STEPs are cached as BREP in `cad/.brep_cache/`; delete it to force a re-read.

## Hardware BOM
**Ordered from McMaster on 2026-12-07.** This is the hardware for the round 4 design (CM4 carrier, steel deck and bezel). The CAD matches it except for the insert pockets: see "Hardware still open in the CAD" below. Boards, cells, the panel, and the printed and lasered parts aren't listed.

The rules: as few types as possible, Torx drive, and one length per thread size.

**Changed 2026-12-26:** the deck and bezel have plain Ø2.7 holes, no countersinks; their screws (14) sit on top of the steel. The closed lid leaves 1.49 mm between deck and bezel, so **those heads must be lower than that** (a standard M2.5 pan head, about 2 mm, is too tall). No deck screw is opposite a bezel screw (10.6 mm apart at the closest). The part number of the new screws isn't recorded yet; the table below is the original order.

### What was ordered
| McMaster | part | qty ordered | used | where |
|---|---|---|---|---|
| 94180A321 | M2.5 tapered brass heat-set insert, 3.4 mm installed length | 1 pack of 100 | 21 | deck supports 9, bezel 5, battery board 3, CM4 carrier 4 |
| 94180A307 | M2 tapered brass heat-set insert, 2.9 mm installed length | 1 pack of 100 | 7 | Detour 4, Modos 3 |
| 92703A157 | M2.5 × 5 Torx flat head, 90°, 18-8 stainless (T8) | 1 pack of 100 | 29 | deck supports 9, bezel 5, battery board 3, keyboard plate 8 (top 4, bottom 4), CM4 carrier 4 |
| 92703A145 | M2 × 6 Torx Plus flat head, 90°, 18-8 stainless (T6 / IP6) | 1 pack of 100 | 7 | Detour 4, Modos 3 |
| 95947A001 | M2.5 F-F hex standoff, 4.5 mm hex, 6 mm, aluminium | 3 | 2 | keyboard plate, front pair |
| 95947A005 | M2.5 F-F hex standoff, 4.5 mm hex, 10 mm, aluminium | 5 | 0 | spare: the CM4 carrier now stands on printed posts |
| 95947A007 | M2.5 F-F hex standoff, 4.5 mm hex, 12 mm, aluminium | 3 | 2 | keyboard plate, back pair |
| 2739A37 | 90° fluteless (zero-flute) countersink, HSS, for 5/32"–13/32" holes | 1 | | not needed any more (was for the steel deck and bezel) |

Already on hand: **M3 × 40** screws for the two hinge pins (they go in the Ø3.05 bores; use a nut or threadlocker to keep them in), and some M2.5 × 5 DIN 965 A2 (Phillips) countersunk as backup.

Not bought: Kapton tape, VHB tape, rubber feet. There is no keyboard daughterboard: it was only a placeholder, and it's out of the model.

### Stack-ups (why these lengths work)
- **Deck and bezel (1.5 mm steel):** an M2.5 screw with 5 mm under the head leaves 3.5 mm of thread below the sheet, which goes into the 3.4 mm insert and on into the 4 mm relief hole under it.
- **Battery board (1.6 PCB):** about 3.4 mm into the insert. The head sits about 1 mm proud on the plain PCB hole, which is fine for this load.
- **Keyboard front standoffs (6 mm):** the standoff sits 0.2 mm into a pocket in the floor, so **the plate height doesn't change** and normal-profile caps still fit. Measured on the model, the floor under it is about 2.6 mm (2.3 in the hex recesses), so the floor screw reaches 2.7 mm into the standoff and leaves a 0.8 mm land above its cone.
  - **Don't countersink the keyboard plate's top holes.** On the plain Ø2.7 hole the head stands about 1.4 mm proud (it's hidden under the deck) and the screw goes in about 2.1 mm: 4.8 of 6 mm used. Countersunk flush it would go in 3.5 mm and the two screws would meet. If they ever do, use an M2.5 × 4 on top.
- **Keyboard back standoffs (12 mm):** on a 1 mm boss. The floor screw's head is sunk about 3.5 mm into the floor, so 2.5 mm of it reaches the standoff.
- **CM4 carrier (four printed posts, 21 and 26 mm tall):** the carrier is screwed down from above into M2.5 inserts in the posts, with the CM4 facing up to the deck, and goes in before the deck. The 40-pin header stays (9.0 mm tall; it may get used for low-battery GPIO), and it sets the 10 mm between the board and the deck. The M2.5 × 5 screws go about 3 mm into the inserts: the head sits about 1 mm proud on the board's plain Ø3 holes.
  - **Heatsink block:** 10 − 4.2 (CM4 on its 3 mm connector stack) − ~1.2 (gap pad, squeezed from 1.5) ≈ **4.6 mm** of copper or aluminium. The gap now depends on two sets of printed supports (the carrier's posts and the deck's), so **measure it on the printed case with the deck on before machining the block**. The pad only takes up 0.3 mm as planned.
- **M2 boards:** M2 × 6 through 1.6 (Detour) or 0.88 (Modos) runs past the 2.9 mm insert into the relief hole. That's fine as long as every M2 insert has a relief.

### Hardware still open in the CAD
- [ ] **Insert pockets: waiting for the insert test block.** The CAD still has the old straight pockets (M2.5 Ø3.6 × 4.5, M2 Ø3.2 × 3.5). Try the inserts in the test block, then set `insert_m25` / `insert_m2`. McMaster's catalogue sizes are M2.5 Ø3.86 and M2 Ø3.0, 8° taper, at least 4.4 and 3.9 deep; a trial build showed there is room for those. **Don't print the final case before this is done.** The taper isn't in the script yet.
- [ ] **USB HDMI Adapter platform: modelled, not test-printed yet.** The board clips into a platform printed with the case bottom, and the deck's flange slides down over its ports (`docs/images/adapter_platform.png`). Print `cad/out/adapter_platform_testfit.stl` and `flange_testfit.stl` and try the real board and cables. **Don't cut the deck before that**: the flange's notches depend on it.
- [ ] **Battery light pipe: first fit test good (2026-12-27), version 2 not tested yet.** The comb sat right over the LEDs. Version 2 has a tighter fit, a flange all round, clips that reach about twice as far, wider feet, and rounded tops that stand 0.35 mm above the flange. Print `cad/out/bambu_lightpipe_holder.3mf` **with supports on** (the flange sticks out under the side it lies on), laser `cad/out/lightpipe_comb.dxf` (or `.svg`) from 3 mm clear acrylic, and try the snap in `lightpipe_slot_coupon.dxf`. The comb file already allows for a 0.16 mm kerf (`lp_kerf`): cut on the line, with no kerf offset in the laser software. With the deck off, snap the holder into the slot from above, then push the comb in from below until it clicks.
- [ ] **Power button and LED pipe: modelled, not tested yet.** Print `cad/out/bambu_power_holder.3mf` **with supports on**, laser `cad/out/power_pipes.dxf` (or `.svg`; kerf already allowed for) from 3 mm clear acrylic, and try the snap in `power_slot_coupon.dxf`. Check that the button slides freely, that the switch clicks, and that the closed lid doesn't press it. **Don't cut the deck before that.**
- [ ] **New place for the Modos board:** its openings in the lid are closed (`modos_cutouts=False`). The new place depends on the mega adapter, the panel's ribbon, and flat USB and HDMI cables coming up through the hinge. See `HANDOFF.md`, task 6. **Don't print the lid before this is done.**
- [ ] **Closing magnets (idea, not decided, nothing modelled):** the original case had magnets to hold it shut. Candidate: one Ø8 × 3 magnet per side in a lid boss, showing through a hole in the bezel and pulling on the deck's steel.
  - Spot: about 20 mm in from each side and 35–40 mm back from the front edge (u 20 / 262, v −170 in the tilted frame). Deck and bezel are solid there, and the lid is about 11 mm deep behind the bezel.
  - The magnet has to come through the bezel. Behind it, the bezel's steel would short out most of the field.
  - The gap from the bezel's face to the deck is 1.5 mm. Estimated pull per N42 magnet across it: Ø8 × 3 about 350 g, Ø10 × 3 about 550 g (upper limits; test before committing). Letting it stand 0.5 mm proud gives Ø8 × 3 about 540 g at 1 mm.
  - The deck must be magnetic: mild steel or 430 stainless, **not 304**.

The separate Modos switch board was dropped on 2026-12-17.

Done on 2026-12-17: front-corner deck screws moved in to 12.5 mm from the case's sides (full holes now) and the side-wall ones to 9.8 mm (more steel around the countersinks), so the round 3 fit-test deck no longer matches, room for the ribbon cables' slack. 2026-12-18: the USB HDMI Adapter clips into a platform on the case floor (no screws).

Done on 2026-12-16: steel at 1.5 mm, bezel on M2.5, 6 / 12 mm keyboard standoffs with countersunk floor screws, 4.5 mm hex, daughterboard bosses removed, countersinks modelled in the deck and bezel (3D only: the DXFs keep the Ø2.7 holes), and the bezel inserts' relief holes shortened so they don't break through the lid.

### Steel deck and bezel notes
- **Thickness: 1.5 mm (16 ga).** The deck's top stays flush with the wall tops whatever the thickness; a thinner sheet only raises its underside. Don't go below 1.5 mm: the screw length and the bezel's 1.49 mm gap to the deck are worked out for it.
- **Insulation (it's conductive):** Kapton on the deck's underside over the battery board and the CM4 carrier. On the bezel's back, a strip along the panel's FPC edge, over the two driver chips on the glass ledge and the FPC fold.
- **Finish:** raw mild steel rusts, especially outdoors. Clear-coat or oil it to keep the raw look, or cut it from stainless instead (430 if the closing magnets go ahead, since 304 isn't magnetic).
- Weight: about 0.4 kg for the deck and 0.2 kg for the bezel (rough, from the outlines).

### Back panel
Two panels for the window in the back wall, both with the case's own three screw positions (Ø2.7 holes):
- `cad/out/back_panel_mesh.dxf`: the outline and holes, to cut mesh.
- `cad/out/back_panel_hex.dxf`: the same outline in steel, with a grille of 35 hexagons (7 mm across the flats, 1.6 mm between them).

A flat panel rests on the three screw tabs, which are 0.7 mm inside the back face: 1.5 mm steel stands 0.8 mm proud, 0.7 mm sheet is flush. The DXFs are drawn as seen from behind the case.

### FR4 alternative (not the plan)
The same screws work in 1.6 mm FR4 (`deck_t` / `bezel_t` at the 1.6 default). Skip the Kapton and the finish. FR4 in a sheet this size was the hard part to source.

### Tools
| tool | for | notes |
|---|---|---|
| Deburring tool | laser edges and holes | |
| Soldering iron with heat-set insert tips (M2, M2.5) | inserts | ~200–220 °C in PLA, hotter for PETG/ASA |
| T6 and T8 Torx drivers | assembly | Torx bits fit the Torx Plus M2 heads |

## Assembly notes

### Steel deck and bezel holes
The Ø2.7 screw holes (9 in the deck, 5 in the bezel) stay plain, as the laser cuts them. Deburr both sides, then apply the finish (clear coat or oil), then the Kapton.

## Status
- Round 3 fit test: everything fitted as measured (2026-12-01).
- Round 4 (branch `cm4-carrier`): CM4 carrier on posts from the floor, with its heatsink touching the deck through a gap pad; USB HDMI Adapter clipped in beside it, behind a one-bend right-side deck flange. Open points are in `docs/design-history.md`.
- Next: test-print the adapter platform, insert pockets, measure the heatsink, lid-to-base cabling and the panel FPC fold, fit-test the light pipe and the power button.
