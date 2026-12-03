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
| `cad/boards/` | STEP models of the boards: keyboard (syndrome), battery, detour, panel, Modos, mega adapter |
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
Fasteners and small parts for one build, counted from `cad/build_case.py` as of the round 3 fit test. The boards, cells, panel and printed or lasered parts are not listed here. Screw lengths come from the stack-up (part thickness + insert depth). Each insert pocket has a 4 mm relief hole under it, so 1 mm longer still works, but shorter won't hold.

### Heat-set inserts
Pockets: **M2.5 Ø3.6 × 4.5 deep**, **M2 Ø3.2 × 3.5 deep** (`insert_m25` / `insert_m2`). These suit the common short inserts (M2.5 × 4, M2 × 3), and the fit test confirmed them.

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
| **M2.5 × 6 countersunk** (DIN 965) | deck → supports | 12 | only ~1.3 mm between the deck and the bezel when closed, so heads must be flush. Countersink the deck holes (the DXF has plain Ø2.7 holes) |
| **M2 × 5 countersunk** (DIN 965) | bezel → lid inserts | 5 | the heads face the deck when the lid is closed, so flush again. Countersink the bezel holes (DXF: Ø2.2). Thin steel won't take a countersink: see below |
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
| VHB / double-sided foam tape | small piece | mega adapter (it has no mounting holes) |
| Rubber feet, ~10 mm stick-on | 4 | optional, not modelled |

### Buy extras
- The keyboard plate has 8 more mount holes (inner and outer pairs) for tuning the flex. They need other standoff lengths: `cad/out/report.md` lists the length for each hole after a build. A small M2.5 standoff kit (3–20 mm) covers them.
- M2.5 screws at 3, 4, 5, 6 and 8 mm and M2 at 4, 5 and 6 mm, in both pan and countersunk heads, cost little and save a reorder when a stack-up comes out different on the print.

### Steel deck or bezel
The countersunk heads assume 1.6 mm FR4. On thin steel, either use the thinnest wafer or ultra-low head you can find and check it against the ~1.3 mm closed gap, or dimple or countersink the hole and check that the head sits flush.

### Not counted yet (on hold or to do)
Power switch, battery LED light pipe, Pi port cut-outs, the daughterboard's final position and USB, and lid-to-base cabling (FPC/HDMI/USB ribbon kits, cable clips). Their fasteners get added when they're designed.

## Status
- Round 3 fit test: everything fitted as measured (2026-12-01).
- Next: lid-to-base cabling and the panel FPC fold, Pi port cut-outs, daughterboard spot and USB, power switch, light pipe for the battery LEDs.
