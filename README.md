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

## Status
- Round 3 fit test: everything fitted as measured (2026-12-01).
- Round 4 (branch `cm4-carrier`): CM4 carrier hung under the deck, USB HDMI Adapter on a one-bend right-side deck flange. Open points are in `docs/design-history.md`.
- Next: measure the USB HDMI Adapter and the heatsink, lid-to-base cabling and the panel FPC fold, power switch, light pipe for the battery LEDs.
