# Handoff for the local FreeCAD session (2026-12-17)

Everything below is on **`main`** (`mcmaster-hardware` was merged on 2026-12-17). Start a new branch from `main` for the next changes.

```
git checkout main && git pull
# in FreeCAD: run cad/claude_bridge.FCMacro once, so the builds show up live
claude          # then: "read HANDOFF.md"
```

Read `CLAUDE.md`, the README's "Hardware still open in the CAD" and the top two sections of `docs/design-history.md` first. Delete this file when its tasks are done.

## Where things stand
- The CAD uses the ordered McMaster hardware, except the insert pockets (task 4).
- The real USB HDMI Adapter is in the model, measured from the user's scans: `cad/boards/cm4_usb_hdmi_adapter.step`, dimensions in `PARTS['hdmi_ad']`, overlay in `docs/images/cm4_adapter_model_vs_scan.jpg`.
- The CM4 carrier scan matches Waveshare's STEP within 0.2 mm, so that file is unchanged. One correction: the RTC coin cell holder from the DWG isn't fitted, so it's out of the model.
- The adapter has **no mounting holes**; it clips into a platform on the case floor (task 1).
- Last build: 2026-12-18, with the adapter in its platform and the carrier on floor posts. No clashes, the carrier and then the deck drop in freely, and the lid sweep shows only the hinge stop from 120°. `deck_plate.dxf` has 11 full circles for 11 deck screws.
- A build alone takes about 2.5 minutes: use `W.run(check=False)` while iterating. Run the full check at the end with `python3 cad/check_parallel.py`.

## Task 1: USB HDMI Adapter platform (modelled 2026-12-18, the user's idea)
The deck-hung holder is gone. The board clips into a platform printed with the case bottom, and the deck's flange, with port notches open at the bottom, slides down over the ports. See round 4f in `docs/design-history.md`. Still to do:
- Test print: `cad/out/adapter_platform_testfit.stl` and `cad/out/flange_testfit.stl`, with the real board and cables, before the steel is cut. Tune `plat_hook_lip` / `plat_hook_t` / `plat_fit` to the snap you want.
- Check on the real board that the hook lips and rails don't touch solder or parts.
- Plug the ribbon cables into the carrier and the adapter, clip in the adapter, then lower the carrier onto its posts and screw it down. Check that 60 mm is enough slack for that.

## Task 2: ribbon cables (loop modelled)
- Ask whether the user has bench-tested HDMI and USB through the cables with the boards jacks up, end to end.
- Measure how far the cables go into the connectors (`ffc_insert`, 4 mm assumed).

## Task 3: front-corner and side-wall deck screws: DONE (2026-12-17)

## Task 6: new place for the Modos board (decided by the user, 2026-12-17)
The lid's openings for the board (button strip, LED window, USB-C slot in the right wall) are closed: `modos_cutouts=False`. The board and its three M2 bosses are still at the old spot, only as a placeholder. **Don't print the lid until the board has its new place.**

Choose the place from the inside, not from the case's outside:
- **The internal adapter board and the panel:** the mega adapter's position follows from the panel's ribbon and its fold at the hinge edge (neither is modelled yet, so do that first). The Modos board's 50-pin and 16-pin ribbon connectors are on its left edge and should face the mega adapter, with short, flat runs.
- **The USB and HDMI cables from the base, through the hinge:** the user expects to have flat cables for both. Find the route through the hinge, then put the board where its USB and HDMI connectors are easy to reach from there. Leave slack for the full lid opening (about 111°) and keep the bends gentle. Add the route as a keep-out to the clash check and the lid sweep.
- To get from the user: the two cables (length, width, thickness, plug sizes, which way they bend), and the position of the HDMI connector on the real board. `PARTS['mb']` only lists the USB-C.
- The board model is the 3-button R1.3; the user's is newer, with 4 buttons. Scan or measure it, holes included, before placing it.
- Decide how the buttons and LEDs are reached, if at all, once the place is known.
- Afterwards, move the bosses, and look again at the bezel screws: there's no middle one on the right because the board was in the way.

## Task 4: insert pockets (WAITING for the user's insert tests)
Some inserts felt tight in the test block, and the user is testing a few more. **Remind them:** the pocket sizes in the CAD are still the old straight ones, and the final case shouldn't be printed until their results are in. Then set `insert_m25` / `insert_m2` and add the taper if the tapered pockets won. Catalogue: M2.5 Ø3.86 × ≥ 4.4, M2 Ø3.0 × ≥ 3.9, 8° taper. A trial build with those sizes had no problems.

## Task 5: build, check, commit
Full `run()` with the clash check and lid sweep; the sweep should only show the hinge stop from 120°. Update the README and `docs/design-history.md`. Commit in steps, and ask before pushing.

## Not now
- **Closing magnets:** an idea only, with numbers in the README. Don't model it unless the user asks. Keep u 20 / 262, v -170 free.
- **Modos switch board:** dropped. Don't add it back.
- Still on hold: power switch.

## To measure on the real boards (calipers)
- **Battery board LEDs (before the deck is cut):** how many, their spacing, and the row's middle from the board's barrel-jack edge (board x) and from its left-wall edge (board y). `lp_led`, `lp_n` and `lp_pitch` in `build_case.py` are guesses. The model assumes the row runs front to back; if it runs left to right, the holder has to be turned.
- Adapter: USB and HDMI shell height above the PCB (6.4 and 6.2 from the scan, ±0.3), PCB thickness (1.6), ribbon connector height.
- Carrier: the 40-pin header (9.0), the fan header (8.5 assumed) and the USB-C jack (3.3 assumed). The header sets the 10 mm between the carrier and the deck, so check it before printing the final case. Then measure the real gap on the print, with the deck on, before machining the heatsink block.
- Modos board: holes, ribbon, USB and HDMI connectors, buttons (task 6).
