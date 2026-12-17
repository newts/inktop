---
description: Swap the Pi 4 for the Waveshare CM4-IO-BASE-A carrier, hung under the deck, with a bent rear flange for the USB/HDMI adapter
---

# Task: CM4 carrier in place of the Pi 4 (branch `cm4-carrier`)

**DONE 2026-12-07 and merged.** Kept as a record; the current tasks are in `HANDOFF.md`.

Read `CLAUDE.md`, the README, `docs/design-history.md` and `cad/boards/cm4_io_base_a.md` first. Work on the `cm4-carrier` branch. Ask the user before deciding anything listed under **Ask first**.

## 0. Keep the current design intact
- Copy `cad/inktop.FCStd` to `cad/inktop_pi4_round3.FCStd` and commit it as the reference for this round.
- Make the build save to `cad/inktop_cm4.FCStd` on this branch. Add a `DOC_NAME` parameter to `build_case.py` (default `'inktop'`, set to `'inktop_cm4'` here) so a build never overwrites the round-3 file.
- Leave the Pi 4 placeholder code in place behind a switch, `host='pi4' | 'cm4'`, defaulting to `'cm4'` on this branch, so you can compare the two layouts.

## 1. Read the board files
- Open `cad/boards/cm4_io_base_a.step` in FreeCAD and check it against the table in `cm4_io_base_a.md`. Fix the table where it's wrong.
- Convert `cad/boards/cm4_io_base_a.dwg` to DXF: use the ODA File Converter if it's installed, or LibreDWG's `dwg2dxf`. Read the positions of the parts the STEP doesn't model: USB-C power, the M.2 connector, CSI ×2 and DSI FPC connectors, the 6-pin USB FFC, the 20-pin HDMI1 FFC and the fan header. Add them to the table. If neither converter is installed, tell the user which one to install and carry on with the STEP.
- Add `cm4` to `PARTS` in `parts.py`, in the same style as the other boards (`file=`, `boxes=`, holes). Use one board frame and write down how it maps to the STEP's coordinates.
- Model the CM4 module as a simple solid: 55 × 40 × 1.2 mm on the CM4 holes, sitting 3.0 mm above the PCB top (the DF40HC(3.0) stack). Model the user's copper heatsink on top of it as a box, with a parameter for its size. **Ask the user for the heatsink's height and footprint.**
- Add a parameter-sized box for the USB HDMI Adapter (placeholder until it's measured): full HDMI + 2× USB-A on the outer edge, 20-pin 0.5 mm and 6-pin 1.0 mm FFC connectors on the inner edge. Include its mounting holes as parameters.
- Parameter `cm4_remove_jacks=True`: leave the RJ45 (`RJ1`) and the USB-A stack (`USB_HOST-2`) out of the model and the clash check. The user plans to desolder both and wire internal USB to the pads.

## 2. Hang the carrier from the deck
- The carrier hangs **upside down** under the deck on M2.5 standoffs at the four Pi-pattern holes, with the CM4 facing up into the deck.
- Between the heatsink and the deck there's a soft gap pad: parameters `pad_t` (default 1.5) and `pad_compress` (default 0.3). The standoff length comes from the stack: deck underside → pad (compressed) → heatsink → CM4 → DF40 stack → PCB top. Work it out in code, and print the stack in the report.
- **Height conflict to report:** the 40-pin header is 9.0 mm tall, which is likely taller than CM4 + heatsink. Show the numbers, then **ask first** whether to (a) remove the header, (b) cut a slot in the deck for it, or (c) raise the deck clearance there.
- Put the board in the old Pi spot (back right), oriented so the +X port edge (HDMI0, and the former USB/RJ45 spot) faces the back wall. Then check against the battery, the daughterboard, the deck ribs and posts, and the hinge. If another orientation or spot is clearly better, propose it and **ask first**.
- Remove the old Pi floor bosses when `host='cm4'`.
- Bottom-side clearance: keep ≥1 mm between the carrier's bottom parts (microSD, H2, KEY1) and anything below. If an M.2 SSD is fitted (parameter `cm4_m2=None | '2230' | '2242'`), include it in the clash check.

## 3. Rear flange on the deck for the adapter
- Bend the deck down at the back edge, behind the carrier, into a flange that holds the USB HDMI Adapter. The adapter's ports go through cutouts in the steel.
- Parameters: `flange_h`, bend radius `bend_r` (default = sheet thickness `deck_t`), K-factor 0.44 for the flat pattern, and bend relief cuts at both ends of the bend. Keep holes and cutouts at least 2 × `deck_t` from the bend line.
- The flange's cutouts are the outside face, so the case's back wall needs an opening the flange can slide into from above when the deck drops in. Cut that opening in `case_bottom`, with 0.5 mm clearance each side for bend tolerance.
- **Check the hinge:** the ports must clear the hinge knuckles and the spine channel throughout the lid sweep. If they can't, say so and **ask first** before moving anything.
- Check that the 60 mm FFC cables reach from the carrier's FFC connectors to the adapter, with a fold allowance. Report the length each one needs.
- Export the deck as a flat-pattern DXF for the laser, with the bend lines on their own layer, as well as the formed STEP. The current `deck_plate.dxf` writer only handles a flat plate.

## 4. Power and internal USB
- Leave a route for 5 V from the battery board to the carrier's USB-C, and for the internal USB pigtails to the keyboard and the Glider. Model them as simple keep-out channels; no cable modelling.

## 5. Finish
- Run the full build with the clash check and lid sweep. Fix or report every clash.
- Update `cad/out/report.md` with the new stack-up, the standoff lengths, the flange size and the FFC lengths.
- Add a "Round 4: CM4 carrier" section to `docs/design-history.md` with the decisions and the open questions. Update the README layout table.
- Commit in steps (board model, carrier placement, flange, docs). Don't push unless the user says to.
