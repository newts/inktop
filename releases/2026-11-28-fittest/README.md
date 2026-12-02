# Inktop – print files (round 3c, test-fit)

> Snapshot of the round 3 fit-test files (fit confirmed 2026-12-01). Only the STEP and DXF files are kept here: Bambu Studio opens the STEP directly, so wherever this README says `.stl`, use the `.step`.

Files are already oriented for printing and moved so they sit at z = 0. Bambu Studio opens the STL or STEP directly. STEP keeps true curves, so the slicer can tessellate it as finely as it likes.

| file | size (mm) | how |
|---|---|---|
| `inktop_base.stl` / `.step` | 287.8 × 212.9 × 53.8 | print, floor on the bed (as modelled) |
| `inktop_lid.stl` / `.step` | 282.0 × 210.8 × 27.4 | print. Exported with the parting face (open side) on the bed. Flip it in Bambu Studio ("Lay on face") if you'd rather have the outer skin down |
| `deck_plate_testfit.stl` | 272.0 × 186.8 × 1.6 | optional; laser-cut `deck_plate.dxf` in cardboard instead |
| `bezel_testfit.stl` | 268.8 × 185.9 × 1.6 | optional; laser-cut `bezel.dxf` in cardboard instead |

**Bed size:** laid flat, every part needs the larger bed (H2D / H2S class). Tilted 45°, the base and lid both fit a 256 × 256 × 256 bed (next section).

## Recommended: print both shells at 45° (fits the 256 bed)
`inktop_base_45deg.stl/.step` and `inktop_lid_45deg.stl/.step` are pre-rotated 45° about the left-right axis and sit on the plate. Drop them in as they are.

| part | footprint × height at 45° | surface needing support, flat → 45° | edge on the plate |
|---|---|---|---|
| base | 235 × 213 × 235 | ~84 → ~9 cm² | right side |
| lid | 209 × 211 × 209 | ~596 → ~12 cm² (flat = open side down) | left side (Modos USB/button openings stay up) |

At 45° the floor, the skin and the side walls all sit right at the 45° self-supporting limit, so almost nothing needs support. The part stands on a thin edge, though:
- Supports: tree, **on build plate only** is enough. Bambu's default threshold (30°) won't put supports on the big 45° faces.
- Brim 5–8 mm on the contact edge. The part is tall and stands on an edge, so the brim matters more for staying put than for warping.
- Material: **PLA, with PLA-support interfaces**. Normal PLA cooling. Leave the door or top open on an enclosed printer.
- With this little support you can print **single-nozzle PLA** and skip the interface material. That also avoids the smaller printable area some dual-nozzle machines have when both nozzles are in use. If you do use both nozzles, check the footprints above against that printer's dual-nozzle area.
- The outer faces show diagonal layer steps the size of the layer height. 0.12–0.16 mm layers make the lid skin look better.
- Slow the outer wall a little in the top third of the base: it's a 235 mm tall, narrow part, and it can wobble.

Larger bed: in PLA, the base also prints well flat, floor down (supports only on the hinge knuckles, the two wall tabs and a few small faces). That's a reasonable choice on the large printer. The lid still prints better at 45°.

PLA notes: PLA softens around 55–60 °C, so it's fine for fit-testing, but a closed case with a Pi inside, or left in a hot car, can sag. Use PETG/ASA/ABS for the one you keep. Heat-set inserts go into PLA at a lower iron temperature (~200–220 °C).

Deck and bezel: laser-cut test pieces from `deck_plate.dxf` and `bezel.dxf` (cardboard works). Both are designed 1.6 mm thick. The bezel sits flush in a 1.6 mm pocket with the panel on top, so thicker card raises the panel by the difference. The deck rests on its supports, so thicker card grows upward: it uses up the ~1.3 mm gap to the bezel when the lid is closed (battery clearance underneath is unchanged).

## Supports (if printing flat)
- **Base:** the hinge knuckles (horizontal cylinders) and the two deck tabs high on the side walls over the battery and Pi need supports. Tree supports, "touching build plate" isn't enough for the tabs; use "everywhere" or paint them.
- **Lid, open side down:** the inside of the skin is a large ceiling, so it needs supports everywhere (tree). Outer skin down instead: the front bevel and side chamfers need supports, but the inside is clean.
- Counterbored screw holes in the base floor open on the bed side. They bridge fine.

## Inserts and hardware
Insert pockets: **M2.5 Ø3.6 × 4.5**, **M2 Ø3.2 × 3.5** (`insert_m25` / `insert_m2` in `cad/build_case.py`). Check these against your inserts before printing.

| where | count |
|---|---|
| base, M2.5 inserts: battery 4, Pi 4, deck supports 12 | 20 |
| base, M2 inserts: detour 4, daughterboard 2 | 6 |
| lid, M2 inserts: bezel 5, Modos board 3 | 8 |
| keyboard plate: M2.5 F-F hex standoffs, 5 mm AF (middle holes) | 2 × 4 mm (front), 2 × 12 mm (back) |
| keyboard plate screws | 4 from the top, M2.5 × ~4. 4 from under the case, M2.5 × ~5 (confirm on the print: the front 4 mm standoffs are shared by both screws) |
| hinge pins | 2 × Ø3 mm pin (bores re-drilled to Ø3.05) |

## Not in this test-fit print
- Cable path between lid and base, and the panel FPC fold (on hold)
- Pi port openings (Pi is a placeholder), daughterboard position and USB (on hold)
- Power switch; light pipe from the battery-level LEDs to the deck (to do)
