> Notes from rounds 1–3, kept as written. File names and paths in here are from before the repo existed: `inktop_wedge.*` is now `cad/build_case.py` / `cad/inktop_pi4_round3.FCStd` (in git history, commit `12a8ad9`), `out_wedge/` is `cad/out/`, `print/` is `releases/2026-11-28-fittest/`, `Body_cleaned_v3_novoids.step` / `LCD-Frame_v2.step` are `cad/source/base_shell.step` / `lid_shell.step`. See the top-level README for the current layout.

# Round 4m: power button and LED pipe (branch `battery-light-pipe`, 2026-12-31)

- **Where:** over the battery board's blue tact switch and the PLD LED behind it, at the board's front left corner. Built by `cad/power_pipe.py`, parameters `pb_*`.
- **How:** one printed holder snaps into a new deck slot (16.4 x 7). In it stand two pieces of 3 mm acrylic: the LED's pipe, clipped in, and a button 5 mm wide that slides and rests on the switch. The switch pushes it back up.
- **Heights:** the button stands 1.15 mm above the deck, and the LED's pipe is level with it when pushed (0.9). The closed bezel is at 1.49, so the lid leaves the button 0.34 mm.
- **Measured by the user:** board's bottom to the top of the cap 7.0, to the top of the switch's body 5.5. Positions from `docs/scans/battery_board_switch.jpg`, about +-0.3 mm. The 0.25 mm travel is assumed.
- The LBAT LED is 2.6 mm behind PLD and has no pipe of its own; a little of its light may reach PLD's.
- **The steel deck has a new slot:** a deck cut before this lacks it.

# Round 4l: changes from the printed bottom (branch `battery-light-pipe`, 2026-12-31)

The user's list after printing the case bottom.

- **Battery board:** the post by the barrel jack (19 mm in from the corner) is gone. A plain support, 4 x 10 mm and part of both walls, carries the board's back left corner instead (`batt_corner`). It stays clear of the jack's solder pins. Three screws hold the board now.
- **Old features removed** (`old_features`): the recess of an old port inside the right wall, with its round hole; two small blades on the floor in front of it; and both side ledges, with the old screw hole in each.
- **Deck screws 11 -> 9:** the middle one of the three on each side is gone, from the case and from the steel. **A deck cut before this has two holes too many and one in the wrong place.**
- **Deck supports stand on the floor:** the two on each side and the front corners are solid columns now. The one over the battery board can't be, because the board is under it. It has a 45 deg wedge to the wall below it, which prints without support.
- **Post right of the battery board** 10 mm further right (`batt_post_right`).
- **No keyboard daughterboard:** the placeholder never stood for a real part. How the keyboard's USB gets from the carrier to the keyboard is open.
- **USB HDMI Adapter's hooks:** lips 0.8 -> 1.2 mm over the board, arms 10 -> 12 mm long.
- **Detour board:** 12 plain posts under it, 8 along the front edge (it had nothing there) and 4 between the screws at the back (`detour_props`). They stop 0.1 mm below the board, so the four screws still set its height.

# Round 4k: back panels and hardware diagram (branch `battery-light-pipe`, 2026-12-30)

- **Two flat back panels** for the window in the back wall, on its three existing screws: a plain outline for mesh, and steel with a hexagon grille. Hexagons point up like the ones on the case floor; 7 mm across the flats and 1.6 mm apart gives three rows inside the window. The case didn't change. The steel one is in the model and the clash check.
- **The tabs set the depth:** they are 0.7 mm inside the back face, the pocket around the window 2.4 mm. A flat sheet touches only the tabs, not the pocket's floor.
- **`bottom_hardware.pdf`** is written by every build from the model's own numbers.

# Round 4j: light pipe, version 2 (branch `battery-light-pipe`, 2026-12-27)

From the user's fit test of version 1: it sat right over the LEDs, but everything was slightly loose and the clips gripped too little.

- **Fit:** play 0.15 -> 0.10 a side (0.2 -> 0.1 across the sheet), and the comb's laser files are drawn 0.08 larger all round for a 0.16 mm kerf. The kerf is a typical value, not measured.
- **Flange all round:** 25 x 10, 1.5 past the 22 x 7 slot on every side, still 0.8 high. The holder needs print supports under its side now.
- **Hooks 0.7 -> 1.3, clips 0.6 -> 1.2.** They bend further going in, so the beams are thinner (0.80-0.85) and the block is 9.3 deep instead of 10, which shares the length between arm and clip. A part on the battery board limits the depth, so they can't simply be made longer.
- **Feet 2.5 -> 3.3 wide** below the links (0.8 between them): about 0.4 more room each way along the row. The tops keep their 2.5 mm windows.
- The deck slot didn't change.
- **Rounded tops** (`lp_dome`, asked for afterwards): each pipe's top is an arc from the flange's face to 0.35 above it in the middle, 1.15 above the deck. With the lid closed the screen is over it, 2.13 away (the bezel frame is well to the side). The curve runs along the LED row only: the laser cuts it in the sheet's profile. Only the comb changed, not the holder.

# Round 4i: plain holes in the steel (branch `battery-light-pipe`, 2026-12-26)

- **No countersinks in the deck and bezel**: the user changed screws. The holes are plain Ø2.7 in the 3D model too; the laser DXFs always were, so they didn't change. The keyboard plate's floor screws keep their cones (printed plastic).
- **Head height:** the heads now sit on the steel, and the closed bezel is 1.49 mm above the deck. The heads must be lower than that. No deck screw is opposite a bezel screw (10.6 mm apart at the closest). The heads aren't modelled: the new screw's size isn't recorded yet.
- **Colours** (2026-12-27): the saved model and the assembly STEP have part colours, and the boards their own STEPs' colours. Shapes are unchanged. The keep-out and key cap envelope helpers start hidden.

# Round 4h: light pipe for the battery LEDs (branch `battery-light-pipe`, 2026-12-25)

- **LED position** from the user's photo (`docs/scans/battery_board_leds.webp`), scaled on the board's mounting holes: 4 LEDs, 4.1 mm apart, front to back, row middle at board x 66.5, y 104.5 (about ±0.5 mm). The first version was a guess on the wrong side of the board.
- **Deck front corners:** the 3D sheet had a skin up to 0.25 mm thick over the case's wall tops there. It's trimmed to the outline of its underside now, which is what the DXF always used.
- **One slot in the steel** (22 x 7), not one hole per LED. The printed holder has the four windows, so a different count or spacing within the slot only changes the holder and the comb. A different place moves the slot.
- **Holder** (`lightpipe_holder`): snaps in from above, with an arm at each end hooking under the sheet. Its lips stand 0.8 mm above the deck; the closed bezel is 1.49 above it. It prints on its long side, so the arms bend along the layers.
- **Comb** (`lightpipe_comb`): 3 mm acrylic, pushed in from below until two clips catch its ears. The links between the teeth are 2 mm tall to limit light crossing over, and the feet are cut parallel to the battery board.
- The clash check includes both parts, and they come down with the deck in the drop-in test.

# Round 4g: the carrier stands on the case floor (branch `carrier-floor-mount`, 2026-12-18)

The user's idea, to make assembly easier. It replaces the hanging mount from round 4.
- **Four posts** printed with the case bottom, under the same four holes. The carrier, its ribbon cables and the gap to the deck don't move: 10 mm from the board to the deck, 4.6 mm heatsink, 1.5 mm pad. The deck still takes the CM4's heat.
- **Posts:** Ø6.5 at the top, to clear the legs of the 40-pin header, and Ø9 from 8 mm below the board. M2.5 inserts. 21 mm tall in front, 26 mm at the back.
- **Deck:** the four carrier holes are gone, which leaves 11 deck screws. Nothing hangs from it, so it comes off without unplugging anything.
- **Assembly order:** plug the ribbon cables into the carrier and the adapter, clip in the adapter, screw down the carrier, then put the pad and the deck on.
- **Watch the heatsink gap.** The hex standoffs set it exactly; now it's the difference between two printed heights. Measure it on the printed case before machining the block.
- **Middle deck post** (right of the battery board) moved 2 mm forward (`batt_post_fwd`). It stood 1.2 mm inside the space kept for the battery's 5 V plug, and the old check had missed it.
- **Checks:** the drop-in test now lowers the carrier first, then the deck over it. FreeCAD's booleans turned out to miss some overlaps without an error, so `cad/check_parallel.py` runs every test twice, with the booleans and on meshes (`cad/check_mesh.py`), on several cores.

# Round 4f: the adapter clips into the case bottom (branch `adapter-platform`, 2026-12-18)

The user's idea, replacing the deck-hung holder from round 4d (`docs/images/adapter_platform.png`).
- **Platform** (`adapter_platform`), printed as part of the case bottom. The PCB rests on its top, inward of the solder bumps by the ports, and on two rails under its short ends. It's hollow, with 1.6 mm walls.
- **Two hook arms** stand free from the floor, about 15–20 mm tall and 1.4 mm thick. Each has a 0.8 mm lip over a short end of the PCB, where the scan shows no parts. The board snaps in from above.
- **Stops** behind the inner edge take the push of a plug. They sit beside the ribbon cables, not in their way.
- **Flange:** the port cutouts are open at the bottom, so the flange slides down over the ports as the deck goes in. It still takes the pull of a plug. In the flat pattern they are notches.
- **Deck:** the holder's two deck screws and inserts are gone, which leaves 15 deck screws.
- The cut-back ledge on the right wall stays: the board has to go in from above.
- Drop-in check: only the deck and the carrier drop in now. The adapter counts as part of the base, so the flange is checked against it.

# Round 4e: Modos openings closed (branch `modos-relocate`, 2026-12-17)

- The lid's button strip, LED window and USB-C slot are gone (`modos_cutouts=False`). The Modos board gets a new place, chosen from the mega adapter and panel ribbon and from flat USB and HDMI cables through the hinge (`HANDOFF.md`, task 6). Until then the board and its bosses stay at the old spot as a placeholder.

# Round 4d: adapter holder, cable slack, deck screws (branch `mcmaster-hardware`, 2026-12-17)

- **Holder for the USB HDMI Adapter** (`adapter_holder`, first version, for the user to approve; `docs/images/hdmi_adapter_holder.png`). A printed cradle under the deck with two M2.5 inserts, screwed down through the deck like everything else. The board slides in from the port side. Ledges carry it at both short ends and under the inner edge, short lips keep it from lifting, and stops behind the inner edge take the push of a plug. The flange takes the pull. It's open behind the ribbon connectors, so the latches stay reachable. Prints without supports, standing on the back of the stops.
- **Your rear screw ledge on the right wall is cut away along the flange opening.** It sat between the adapter and the deck, so the deck could not have been lowered in with the adapter on it. The closed-case clash check can't see that, so `check_case.py` now also lowers the deck, with everything hung from it, into the base.
- **Ribbon cables:** `ffc_gap` 6 -> 11. The slack of the 60 mm kit cables is an S under the carrier's edge, bends R3 or larger, kept free as `KEEPOUT_ffc_hdmi` / `KEEPOUT_ffc_usb` (`docs/images/cm4_row_ffc_loop.png`). The length in each connector (4 mm) is still an estimate. The back row can still lose 6 mm of width.
- **Front-corner deck screws** moved from 8.3 to 12.5 mm from the case's sides (`front_screw_in`). The holes are whole, with at least 1.7 mm of steel around the countersinks, and the ledge under them is solid. At 20 mm the support overhangs the ledge.
- **Side-wall deck screws** (seven) moved in 1.5 mm, from 8.3 to 9.8 mm from the case's sides (`side_screw_in`), agreed with the user. That leaves about 1.75 mm of steel outside a full Ø5.5 countersink instead of about 0.5. The tab over the battery is 1.6 mm wider to keep a wall around its insert.

# Round 4c: the real CM4 boards (branch `mcmaster-hardware`, 2026-12-17)

Measured from 600 dpi scans of the user's boards (`docs/scans/cm4_boards_*.jpg`; overlay `docs/images/cm4_adapter_model_vs_scan.jpg`).

- **Carrier:** its 8 mounting holes fit Waveshare's STEP within 0.2 mm, and the ribbon connectors, M.2 socket and microSD are where the model has them. The DWG's CR1220 holder isn't fitted, so it's out of the model.
- **USB HDMI Adapter:** 55.8 × 22.95 mm (the placeholder was 60 × 25), with **no mounting holes**. The model is `cad/boards/cm4_usb_hdmi_adapter.step`. Its two standoffs and deck holes are gone; it needs a printed holder (`HANDOFF.md`).
- **The adapter now sits in line with the carrier.** Both ribbon connectors then line up within 0.1 mm, 7.6 (HDMI) and 8.6 mm (USB) apart.
- The flange's cutouts follow the measured ports and start at the shells, not at the PCB, so more steel is left under them.
- `ad_drop` (deck underside to the adapter's PCB) replaces `ad_standoff` and stays at 15 mm.

# Round 4b: McMaster hardware (branch `mcmaster-hardware`, 2026-12-16)

- The CAD now uses the ordered hardware: deck and bezel 1.5 mm steel, M2.5 × 5 flat heads, M2.5 bezel inserts and holes, 6 mm (front) and 12 mm (back) keyboard standoffs, 4.5 mm hex.
- **Floor screws:** each flat head sits in a 90° cone with a bore below it, instead of the Ø5.2 counterbore. The head never stands proud of the case bottom. The front floor is about 2.6 mm under the standoffs, not 3.5 as the README assumed, so the keyboard plate's top holes must stay plain or the screws meet.
- **Bezel inserts:** the relief holes of the two front ones came within about 0.1 mm of the lid's outside before this change, and would have broken through with the M2.5 pockets. Relief holes in the lid now always leave 1.5 mm (`lid_skin_min`).
- **Adapter standoffs fixed at 15 mm** (`ad_standoff`). With 1.5 mm steel the script would have picked 12 mm, which puts the placeholder adapter into the right wall (72.7 mm³ clash).
- The daughterboard's bosses are gone; its placeholder sits on 1 mm of tape.
- **Switch board dropped** (2026-12-17). Its model and scans stay in the repo as a record.
- **Open:** insert pocket sizes (waiting for the test block), front-corner deck screws to move inward, closing magnets (idea; see the README).

# Round 4: CM4 carrier (branch `cm4-carrier`, 2026-12-07)

The Pi 4 is replaced by the Waveshare CM4-IO-BASE-A, hung under the deck. The USB HDMI Adapter sits on a flange bent down from the deck. Switch back with `host='pi4'`; the round 3 assembly is in git history as `cad/inktop_pi4_round3.FCStd` (commit `12a8ad9`), and this branch builds `cad/inktop_cm4.FCStd` (`DOC_NAME`). Numbers are in `cad/out/report.md`.

## Decisions
- **Board data:** the STEP was checked in FreeCAD, and the DWG converted with the ODA File Converter and registered to it exactly (DXF = STEP + (436.134, 224.680)). The DWG supplied the parts the STEP leaves out: USB-C power, fan header, 3 CSI/DSI FFCs, the HDMI1 and USB FFCs (both bottom side, +X edge), the M.2 socket and a CR1220 holder. The DWG is 2D, so their heights are assumed; see `cad/boards/cm4_io_base_a.md`.
- **Orientation:** components up (PCB below, CM4 facing the deck), port edge (+X) toward the **right wall**, 40-pin header at the back. Facing the back wall didn't fit: the 84.8 mm board would have to run front to back, and there are only about 66 mm between the hinge shelf and the detour.
- **Flange on the right, not the back:** the deck stops in front of the hinge shelf, and the shelf's underside (z 35.1) is lower than the deck. A back flange would sit 15 mm inside the back wall with the shelf over it. It would also need three bends, and the brake here does one clean bend. The right-side flange is a single 90° bend down, and it drops into an opening in the right wall when the deck goes in. The ports are well away from the hinge.
- **Stack:** deck → gap pad (1.5, compressed 0.3) → copper heatsink → CM4 → DF40HC(3.0) → PCB, on **4 × M2.5 F-F 10 mm** stock standoffs. The 40-pin header stays on, so its height sets the stack: 9.0 + 1.0 clearance = 10. The heatsink fills the rest, **53 × 40 × 4.6**, offset 1 mm to clear the fan header; it is to be machined or found to suit. The pad absorbs the tolerance.
- **No new hardware types:** the carrier, adapter and deck use M2.5 throughout.
- **Jacks:** the RJ45 and USB-A stack are left out of the model (`cm4_remove_jacks`), since they're to be desoldered. Internal USB comes from their pads.
- **Daughterboard** moved left of the carrier, leaving 15 mm for a right-angle USB-C power plug. The Pi's floor bosses are gone. Its deck post moved to the gap in front of the carrier, and the right-wall deck tab is replaced by the flange.
- **Width:** `squeeze` is now fixed at the fit-tested 10.5 mm. The CM4 back row is the tightest limit (19.5 mm could come out), so it has 9 mm spare at 10.5.
- **Deck file:** `deck_plate.dxf` is now the flat pattern: K 0.44, inside radius = sheet thickness, bend centre line on its own layer, tangents on another. The formed deck is in `deck_plate.step`.

## Open questions
- **USB HDMI Adapter:** its box, ports, holes and FFC connector positions are placeholders (`hdmi_ad`). Measure or scan it, then the flange cutouts are final.
- **Heatsink:** 53 × 40 × 4.6 copper, or anything that fits once the pad is compressed. If it comes out taller, the standoffs go to the next stock length and the header clearance grows.
- **Assumed heights** (2D DWG): fan header 8.5, CR1220 holder 4.2, 15-pin FFCs 2.5, USB-C 3.3. Check them on the real board.
- **FFC contact sides:** both carrier FFC connectors are on its bottom side and the adapter's are on its top. Order the right type (same-side or opposite-side contacts).
- **5 V feed:** use an up-angle USB-A plug at the battery board, or a soldered pigtail, plus a right-angle USB-C plug at the carrier. Both are kept free as `KEEPOUT_5v`.
- **Glider USB:** its keep-out stops at the deck's back edge; the rest goes with the lid cabling (still on hold).
- **Deck screws:** the carrier and adapter screws go down through the deck like the existing deck screws, and the lid closes 1.5 mm above the deck. They need low heads or countersinks; the same applies to the other deck screws.

---

# Inktop case – round 3 (your case parts, scaled)

## Status (2026-11-28, round 3)
- **Uses your parts:** `Body_cleaned_v3_novoids.step` (base) + `LCD-Frame_v2.step` (lid), scaled **uniformly by 1.17** about their own origin, so the hinge keeps its shape and its ~111° stop. Case 292.5 × 212.9 before the width squeeze (282.0 × 212.9 now, see below), closed about 31.6 mm at the front and 61.3 at the back (wedge).
- What sets 1.17: battery cells under the hinge shelf (1.165), base depth for keyboard + detour + battery (1.158), lid depth for the panel + FPC fold (1.136). The width has about 50 mm of slack to squeeze in a later round.
- **Layout follows your wedge** (6.19° parting slope). Keyboard and detour are tilted parallel to it, keys level with each other, caps 1 mm under the lid face. The battery (back-left, barrel jack through the back wall) and Pi placeholder (back-right) sit flat behind them, with the daughterboard between. The detour can't sit on a raised deck over the battery (that would need scale ≈1.5); the lower deck (below) sits flush with the wall tops instead.
- Lid: bezel sits flush in a pocket in the lid's bottom face. Panel on it, FPC edge toward the hinge. Modos board against the right wall (USB-C slot, button strip, LED window), mega adapter left of it. Your rear ledge inside the lid was removed to make room for the panel.
- **Keycaps:** switches are Outemu low-profile blues (MX stem). The layout plans for **Cherry-profile caps** (R1 ≈ 9.4 mm, `cap_extra=4.4` over the modelled 5.5 mm low-profile caps, margin included). Low-profile caps are the backup and just get more clearance. Keyboard and detour are 4.4 mm lower; the floor gets a pocket up to 1.8 mm deep under the switch pins (≥2 mm floor left). The cyan `ENVELOPE_planned_caps` solid stands in for the tall caps in the clash check. Check that a real cap's skirt doesn't reach more than ~4.9 mm below the stem top, or it will hit the plate before the switch bottoms out.
- Pin bores re-drilled at Ø3.05 after scaling (`keep_pin_d`), so a standard 3 mm pin still fits.
- The EC11 is cut out of the detour model (keyswitch assumed).
- **Clash check:** none closed. Lid sweep clean to 111°; from 120° it's your hinge's opening stop.
- **Width squeeze (round 3b):** 10.5 mm out, half of the 21.2 mm that would fit. The limit is the keyboard against the chamfered front corners of the base with 1 mm clearance. The other limits: lid 43.0, back row 51.6, deck posts 35.4. Only the slab between x 36 and 214 (scale 1) is narrowed (×0.95); both ends, including the hinge knuckles, pins, side port and corners, move rigidly and keep their exact shape. All bosses, inserts, pockets and cut-outs are built after the squeeze, so none of them distort. Case now **282.0 × 212.9**.
- **Lower deck:** a flat sheet parallel to the parting face, top flush with the wall tops. Its outline comes from your inner walls at deck height (clipped clear of the recesses in the front wall, 0.3 mm clearance). It has openings for the keyboard caps, detour caps, the detour key that replaces the EC11, and the OLED. Supports: see below. It clears the battery cells by 1.7 mm; Cherry caps stand 0.5 mm above it. Laser file: `out_wedge/deck_plate.dxf`. A thinner steel sheet keeps the top flush and just raises its underside.
- **Keyboard is plate-mounted** (round 3c). Every plate hole (3 per corner group: x ±37.6 / ±53.0 / ±66.8) has a printed boss carrying a stock M2.5 F-F hex standoff (5 mm AF). The PCB edge is 3.85 mm from each hole, so standoffs pass it with about 1 mm to spare. Front row: 4 mm standoffs on 1.8 mm bosses. Back row: 12 mm on 1.0 mm bosses. One screw goes down through the plate, one comes up through the floor (counterbored), so there are no inserts in the thin front floor. Middle holes are fitted by default (`kb_plate_mounts='middle'`); the others are spares for tuning the spring. The PCB-ear board-mount bosses are gone. Table in `out_wedge/report.md`.
- **Deck supports:** ribs rise from your side ledges (2 per side) and front-corner ledges (1 per side) to the deck, plus wall columns beside the detour, wall tabs over the battery/Pi, and 2 posts in the back row. All take M2.5 heat-set inserts.
- Your `Body_cleaned_v3_novoids.step` is flagged invalid by OpenCascade straight from the file (before any scaling). Booleans on it still work, but your CAD might want to repair it.
- **On hold:** lid-to-base cabling + panel FPC fold (the FPC is excluded from the clash check), Pi port cut-outs, daughterboard spot/USB.

## Next: mechanical fit test (printing 2026-11-28)
- Lid printed at 45° on the 256 printer (`print/inktop_lid_45deg`), base flat on the large printer (`print/inktop_base`), both PLA (fit-test only, since PLA softens around 55–60 °C). Deck and bezel laser-cut in matte cardboard from the DXFs.
- Check:
  - hinge pins (Ø3 in Ø3.05 bores) and the 111° opening
  - keyboard plate on its standoffs, and Cherry cap clearance to the lid
  - deck on its ribs and tabs (card thickness vs the ~1.3 mm gap to the bezel)
  - bezel in its pocket, and the panel and Modos board in the lid
  - battery and Pi fit
  - insert pocket sizes
  - USB-C, button and LED openings line up
- Bring back the measured fixes. Then pick up: on-hold items, power switch, light pipe.

## To do later
- Power switch (place + cut-out).
- Light pipe from the battery board's level LEDs up to the deck (needs the LED positions on the battery board).

## Round 3 files
| file | what |
|---|---|
| `inktop_wedge.py` | layout + build (params at the top, `run()` builds, exports, checks) |
| `inktop_wedge_check.py` | clash check + lid sweep |
| `inktop_wedge.FCStd` | assembly with your scaled parts modified (bosses, inserts, cut-outs) |
| `out_wedge/case_bottom.*`, `case_top.*` | printed parts (STEP/STL) |
| `out_wedge/lid_bezel.*`, `bezel.dxf` | bezel (DXF in its own plane) |
| `out_wedge/inktop_wedge_assembly.step` | whole assembly for Onshape |
| `out_wedge/report.md`, `interference.md` | numbers + clash list |
| `out_wedge/deck_plate.step`, `deck_plate.dxf` | lower deck (DXF in its own plane) |
| `claude_bridge.FCMacro` | run once in FreeCAD so Claude's build runs live in your GUI |

Rebuild: `freecadcmd -c "import sys; sys.path.insert(0,'.'); import inktop_wedge as W; W.run()"` from this folder, or in the GUI via the bridge. Board STEPs are cached as BREP in `../steps/.brep_cache` (delete it to re-read).

---

## Scanned parts (2026-12-06)

Measured from the 600 dpi scans in `docs/scans/`; source is `cad/boards/make_scanned_parts.py`. Outlines and holes are good to about ±0.2 mm. A flatbed scan can't show heights, so those are estimates to check with calipers. Overlays: `docs/images/*_model_vs_scan.png`.

- **Modos switch board "CYS_5key_004" with its taped buttons** (`switch_board_cys5key.step/.stl`, one part)
  - The board is 50.0 × 19.8 mm. Four Ø2.3 holes (M2) sit 1.65 mm in from the ends and 1.6 mm in from the long edges, a 46.7 × 16.6 pattern.
  - Five 5.2 mm tact switches (Power, Menu, +, −, Exit), 8.5 mm pitch, centred 11.45 mm from the connector edge. Power is the one with the yellow top.
  - G/R LEDs left of Power.
  - The 8-pin 1.25 mm right-angle header is very low profile, centred on the connector edge (15.6 wide, 4.9 deep). The cable leaves straight out of that edge.
  - **Buttons:** five discrete caps on black tape. Back to front the stack is board | switches | button flanges | tape | plate, with the caps poking through the plate. The tape only holds the buttons in the plate when the board is off. Each button sits on its switch centre; on the loose tape they measured 8.3 pitch, but the plate holes set the real positions.
  - **Cap diameter (the critical one):** 4.96 ±0.06 mm. The flat face is 4.42 mm, and the edge is rounded about 0.3 mm. That comes from an edge fit on all 15 caps in 3 scans. Plate holes about 5.3–5.4 for a free fit.
  - **Only 4 caps are fitted.** The newer Modos board has 4 buttons, so the cap at the long-tape end (over Power) is left off. The tape keeps all 5 holes.
  - Flange Ø7.0. The tape is 49.1 × 15.6 with Ø5.5 holes and runs 12.3 mm past the first button and 3.5 mm past the last.
  - Estimated: PCB 1.6, switch tops 1.5 above the PCB, header 1.5 tall, flange 1.0 thick, cap 2.5 proud of the flange, tape 0.15 thick.
- **Pi 4 aluminium case** (`pi4_case_alu.step`)
  - The envelope over the fin tips is 89.5 × 58.2 × 25.5. It splits 9.65 mm up from the bottom face.
  - The bottom face has the 4 screw holes, in the Pi pattern of 58 × 49. They're 7.0 mm from the SD-card end and centred across the width.
  - Side ports land on the Pi 4 port positions plus 3.5 mm from the SD end, to within 0.2 mm. That puts the Pi's SD edge 3.5 mm in and the PCB top 6.35 mm above the bottom face.
  - Not from scans: the GPIO slot on top is approximate, and the USB/Ethernet end openings come from the Pi 4 drawing, since that end wasn't scanned. Fins aren't modelled.
  - Model frame: origin at the SD end, port side, bottom face; +X toward USB, +Y toward GPIO.

## To check: Modos board revision

- `cad/boards/mb_r1p3_with_parts.step` is Glider **R1.3**: 3 side buttons (EVQPUL) at x 82.5, y 32.5 / 43.5 / 54.5, and M2 holes at (0, 0), (77, 48.5), (0, 73). It matches `pcb/mainboard/pcb.kicad_pcb` R1.3 in Modos-Labs/glider exactly, and that's still the newest board in the repo as of 2026-12-06. The Glider 6 case (`case/060`) also has 3 keys at 11 mm pitch.
- The board in the build is a newer rev with **4 buttons**. Before the lid cut-outs are final, check on the real board that the 3 mounting holes, the outline, the USB-C position and the button strip still match R1.3, and find where the 4th button is.

# Round 2 (superseded; files kept)

## Status (2026-11-27, round 2c)
- Full FR4 deck, detour with a keyswitch, and the hinge copied from your reference body. Case 235.7 × 193.3, closed 69.0 mm, lid opens about 111° (kept for now).
- **Next:** measurement corrections from checking the real parts. Then lid-to-base cabling and the FPC fold, Pi port cut-outs, the daughterboard's spot and USB, and a detour STEP with the keyswitch.
- **Parked:** overall thickness, and the battery boss vs the 2×9 header.
- **Rebuild:** with FreeCAD open, run `/tmp/.mount_FreeCA*/usr/bin/freecadcmd inktop_case.FCMacro`, then `... inktop_interference.py`, then `python3 inktop_check.py`.

## Open these
| file | what |
|---|---|
| `inktop_case.FCStd` | **FreeCAD assembly.** It has the printed bottom and top, the FR4 deck, the FR4 bezel, spacers and nuts, placeholders, and every board/panel STEP placed inside. Built with FreeCAD 1.1.4. |
| `inktop_case_clashes.FCStd` | The same assembly plus red `CLASH_*` solids wherever two real solids overlap. |
| `out/inktop_assembly.step` | The whole assembly as one STEP, for Onshape. |
| `out/case_bottom.step/.stl`, `out/case_top.step/.stl` | The two printed parts. |
| `out/deck_plate_full.dxf`, `out/bezel_FR4.dxf` | Laser files for the FR4 parts (mm). |
| `out/interference.md` | Clash list from the real geometry. |
| `out/report_*.md`, `out/top_*.svg`, `out/side_*.svg` | Height stack and plan/side previews for each variant. |

The FCStd is built headless, so all parts are grey. To get colours, run `inktop_case.FCMacro` from FreeCAD's Macro menu; it rebuilds the document with colours.

## Changing it
1. Edit `PARAMS` in `inktop_layout.py`, or put `OVERRIDES` at the top of the macro.
2. Run the macro. It rebuilds everything and re-exports.
3. Optionally run `freecadcmd inktop_interference.py` for the clash list.
4. Run `python3 inktop_check.py` for the DXFs and SVGs (no FreeCAD needed).

Useful switches:
- `deck_style='full'|'partial'`
- `detour_top='switch'|'knob'`
- `detour_mode='deck'|'rear_strip'`
- `lid_angle=110` (view only; opens the lid)
- `kb_plate_mounts=[...]` uses a subset of the 12 plate screws, to tune springiness

## What changed from round 1
- **Full-size FR4 deck** (default):
  - The keyboard PCB drops through a cut-out and sits flush with the deck. The cut-out has notches for the 4 PCB ears.
  - The plate screws down onto the deck from above at all 12 plate holes, using M2.5 screws, 2.2 mm spacers and nuts under the deck.
  - The deck sits on 14 posts with M2.5 heat-set inserts.
  - The partial deck (board-mount from below) is still available as `deck_style='partial'`.
- **Detour uses a keyswitch instead of the EC11**: the base drops from 65.7 mm to 53.3 mm, so the closed total is 69 mm instead of 81 mm.
- **Heat-set insert pockets** replace the PEM pockets:
  - M2.5: Ø3.6 × 4.5 mm deep
  - M2: Ø3.2 × 3.5 mm deep
  - Tune them with `insert_m25` / `insert_m2`.
- **FR4 bezel** with a DXF.
- **Real Modos board (`mb_r1p3_with_parts.step`)**:
  - It sits against the lid's right wall. USB-C comes out through a 12 × 7 mm slot in the right wall.
  - The three side buttons are reached through a cut-out in the lid back, in the strip between the buttons and the wall. The two LEDs get their own small window.
  - The 50-pin and 16-pin FPC connectors face left, toward the mega adapter.
  - The right-middle bezel screw was dropped because the board now uses that edge.
- **Keyboard daughterboard placeholder** (16 × 40 × 6) in the gap between battery and Pi, on 2 M2 bosses.

## Open problems
1. **Thickness** (parked). The 18650 stack sets the deck at 33 mm. The keyboard keycaps are at 48.7 and the detour keycaps at 52.3, so the base is 53.3 and the closed total is 69 mm. The walls rise 18.7 mm above the deck to clear the detour keys.
2. **Keyboard plate screws are only 1.5 mm outside the PCB edge.** In the deck they become U-notches that open into the cut-out. The nut under the deck sits partly under the PCB edge, which works because the PCB is flush with the deck and nothing is below it there. Tightening the screws pulls the plate down onto the spacers, and the spacers press partly on the PCB edge. Check that no PCB parts sit within about 2.5 mm of the edge at those 12 points.
3. **Battery boss at hole (18.85, 5.8) vs the 2×9 header** (parked). It is D-cut, which leaves about 0.25 mm of wall next to the insert.
4. **The panel FPC is modelled unfolded** and shows as a clash through the lid's back wall. It really folds 180° behind the panel within the 4 mm `fpc_bend` allowance. That fold, and the FPC route to the mega adapter, are not modelled.
5. **Mega adapter has no mounting holes.** It has 4 locating posts; use VHB. Its FPC stubs in the STEP are vertical (10.6 mm), which is not how the real cables lie.
6. **Lid thickness is 15.7 mm**, set by the mega adapter's connectors (7.6 mm) behind the panel. The Modos board's parts are 6.1 mm.
7. **Lid-to-base cabling, Pi port cutouts, and the daughterboard's position and USB** are not done yet.
8. The battery board sits on its bosses with a 0.1 mm overlap in the clash check. That's just the board's bottom parts touching the boss tops; harmless.

## Round 2b: hinges and reference-body cleanup
- **Reference bodies:** the two "voids" in `Body_cleaned_v2` and `v3` were zero-volume slivers in the right wall, not decoration pockets. Cleaned copies (originals untouched):
  - `../steps/Body_cleaned_v2 - Part 1_novoids.step`
  - `../../Body_cleaned_v3_novoids.step`
- **Your reference body already has a hinge:**
  - Ø12 knuckles about 4.2 mm wide, four per side (x 0–29 and 221–250), each with a matching Ø12.1 clearance gap.
  - Ø3.04 pin. The axis is about 7 mm in from the back and 6 mm below the top.
  - A Ø12.1 relief channel runs between the two hinge sets.
- **The case now uses that hinge** (round 2c). Parameters are the `hinge_*` entries in `PARAMS`:
  - The axis is 7 mm in from the base back face and 6 mm below the parting line.
  - Each end has 4 base knuckles (4.0 mm, 8.333 pitch) interleaved with 3 lid knuckles (4.1 mm), with 0.117 mm axial gaps. Ø3.05 pin through the end set, with a Ø6 × 2 counterbore for the head on the outside.
  - Between the two ends, a Ø12 lid "spine" runs in a Ø12.125 channel in the base. It's hollowed to Ø8 as a future cable route; set `hinge_spine_bore=0` for solid.
  - At the back, the base drops to a hinge bar (with a shelf under the channel). The lid comes down to the axis in a "beak" in front of it, and the lid's back face is 2.5 mm in front of the axis, as in your LCD frame.
- **What that changed:**
  - The lid can't reach past the axis, so the base sticks out 9.5 mm behind the lid. The base is now 193.3 deep (was 184.7); the lid is 183.8.
  - The detour moved forward to stay in front of the hinge strip.
  - The FR4 bezel stops at the hinge strip, at y 179.3. The DXF is updated.
- **Opening limit is about 111°.** The lid's web hits the top-back corner of the base lip. Your reference geometry stops in about the same place. Rounding or lowering that lip would let it open further.
- **Lid sweep check** (`inktop_interference.py`, 0–150°): no case_top/case_bottom contact up to 110°, and from 130° on it's the opening stop described above. The other hits come from STEP models that don't match the real build:
  - At 0–20°, the detour STEP still contains the EC11 encoder, not the keyswitch the layout assumes.
  - From 110°, the panel's FPC is modelled flat, so it sticks out behind the lid and swings into the base. Folded, it would sit behind the panel.
