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
| `cad/boards/` | STEP models of the boards: keyboard (syndrome), battery, detour, panel, Modos, mega adapter, Modos switch board (with its taped buttons), Pi 4 case |
| `cad/boards/make_scanned_parts.py` | CadQuery source for `switch_board_cys5key.step/.stl` and `pi4_case_alu.step`, measured from `docs/scans/` |
| `docs/scans/` | 600 dpi flatbed scans (with ruler) that the scanned-part models were measured from |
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

## Status
- Round 3 fit test: everything fitted as measured (2026-12-01).
- Next: lid-to-base cabling and the panel FPC fold, Pi port cut-outs, daughterboard spot and USB, power switch, light pipe for the battery LEDs.
