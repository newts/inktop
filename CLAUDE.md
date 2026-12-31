# Inktop: notes for Claude

An e-ink laptop. The README has the file layout; `docs/design-history.md` has the decisions from rounds 1–3. Read both before changing the CAD.

## How the CAD works
- `cad/build_case.py` builds everything. Parameters are at the top, and `run()` builds, exports and checks. `cad/parts.py` holds the board dimensions (`PARTS`).
- Build from `cad/`, headless:
  `freecadcmd -c "import sys; sys.path.insert(0,'.'); import build_case as W; W.run()"`
- The full check: `W.run(check=False)`, then `python3 cad/check_parallel.py`. It runs on several cores and does every test twice, with FreeCAD's booleans and on meshes. A new part must be added to `NAMES` in `cad/check_case.py`; the check stops with an error if one is missing. The check inside `run()` is slower and uses only the booleans, which can miss an overlap without an error.
- Live in the GUI: the user runs `cad/claude_bridge.FCMacro` once per FreeCAD session. After that, any script dropped into `cad/bridge/in/` runs in their open FreeCAD, so they watch each build. Use the bridge when they have FreeCAD open.
- Board STEPs are cached as BREP in `cad/.brep_cache/`; delete an entry to force a re-read.
- `cad/out/` is build output, kept in git: commit it with the CAD change that made it, once the full check passes. Delete files for parts that no longer exist. The exception is `inktop_assembly.step` (about 90 MB, git-ignored): any build makes it again. `cad/inktop_cm4.FCStd` is rewritten by each build.
- Colours: `cad/color_model.py` adds them at the end of a build, in a second, windowless FreeCAD (a headless one can't save colours). The part colours are the ones given to `feat()`; the boards take their own STEPs' face colours, cached in `cad/.brep_cache/`. A new board needs a line in its `SOURCE`.
- `tools/step_bbox.py` reads part bounding boxes from a STEP without FreeCAD.

## Conventions
- Units are mm. Case frame: +X right, +Y back (toward the hinge), +Z up. The case shells are the user's own (`cad/source/`), scaled uniformly by 1.17.
- Keep the clash check and the lid sweep clean after every change (`cad/check_parallel.py`), and report what changed in `cad/out/report.md`.
- Hardware: as few screw and heat-set insert types as possible (inserts are the costly part). M2.5 is the standard here; the user has plenty of M3 at work too.
- Every DXF must carry its units (mm, 1:1): write them only with `write_dxf` in `cad/laser2d.py`.
- Deck and bezel are laser-cut steel. Fit tests are printed in PLA and cut from card first.
- Don't edit the files in `releases/`; they record what was actually made.
- Work on a branch, and commit with clear messages.
