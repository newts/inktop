# Handoff for the local FreeCAD session (2026-12-17)

Branch: **`mcmaster-hardware`** (not merged to `main` yet). Everything below is on it.

```
git fetch && git checkout mcmaster-hardware && git pull
# in FreeCAD: run cad/claude_bridge.FCMacro once, so the builds show up live
claude          # then: "read HANDOFF.md and start with task 1"
```

Read `CLAUDE.md`, the README's "Hardware still open in the CAD" and the top two sections of `docs/design-history.md` first. Delete this file when its tasks are done.

## Where things stand
- The CAD uses the ordered McMaster hardware, except the insert pockets (task 4).
- The real USB HDMI Adapter is in the model, measured from the user's scans: `cad/boards/cm4_usb_hdmi_adapter.step`, dimensions in `PARTS['hdmi_ad']`, overlay in `docs/images/cm4_adapter_model_vs_scan.jpg`.
- The CM4 carrier scan matches Waveshare's STEP within 0.2 mm, so that file is unchanged. One correction: the RTC coin cell holder from the DWG isn't fitted, so it's out of the model.
- The adapter has **no mounting holes**. Its two standoffs and deck holes are gone, and nothing holds it in the model yet.
- Last build: 2026-12-17, with the measured adapter. No clashes, and the lid sweep shows only the hinge stop from 120°. The 13 full circles in `deck_plate.dxf` plus the 2 cut-open corner holes (task 3) make 15 deck screws.
- A headless build with the clash check takes about 25 minutes in the cloud (the build alone is 2.5). Use `W.run(check=False)` while iterating, and the full check at the end.

## Task 1: printed holder for the USB HDMI Adapter
Agree the concept with the user before modelling it in detail.

**Position now** (T frame): PCB top 15.0 mm below the deck's underside (`ad_drop`; at least 11.3 so the cutouts stay 2 × `deck_t` from the bend). Port edge 0.15 mm inside the flange. In line with the carrier, so the ribbon connectors face each other.

**Adapter frame** (origin at the port edge, USB end; +x out through the flange, +y toward the hinge, +z up toward the deck):

| part | x | y | z |
|---|---|---|---|
| PCB | -22.95 .. 0 | 0 .. 55.8 | -1.6 .. 0 |
| USB-A 1 / 2 | -9.15 .. 0.55 | 2.45 .. 15.35 / 20.65 .. 33.55 | 0 .. 6.4 |
| HDMI | -9.45 .. 1.65 | 38.4 .. 53.2 | 0 .. 6.2 |
| USB ribbon connector | -22.7 .. -17.3 | 2.5 .. 15.5 | 0 .. 2.3 (est.) |
| HDMI ribbon connector | -23.75 .. -18.0 | 20.1 .. 35.3 | 0 .. 2.3 (est.) |

**Where the holder can touch the board**
- Both short ends, about 2 mm wide. The shield tabs flare about 0.6 mm past each USB shell, so check that on the real board.
- The inner edge between and beside the ribbon connectors: y 16 to 19.5 and y 36 to 55.
- The underside, inward of x -12. Nearer the port edge there are solder bumps (about 0.4 mm, est.).
- From above, the strip x -10 to -17 has no tall parts, but it does have small ones (a capacitor near y 18). 15 mm of height is free there up to the deck, so it's the place for the screw bosses.

**Suggested concept:** a cradle hung from the deck. It has ledges under both short ends, a stop behind the inner edge, and two bosses with the same M2.5 inserts, screwed down through the deck with the same M2.5 × 5 flat heads. The stop takes the push when a plug goes in; the flange takes the pull, because the PCB's port edge can't pass the cutouts. No new hardware types.
- Assembly order: adapter into the cradle, ports out through the flange, then the two deck screws. Keep it removable without desoldering anything.
- Leave the ribbon connectors' latches reachable, or make sure the cables go in before the cradle.
- Add the two screw holes to the deck (formed and flat pattern), with countersinks in the 3D like the others, and add the holder to the clash check and the STL/STEP exports.

**Test print:** flange and adapter only, with a strip of card or a printed flange, before the steel is cut.

## Task 2: ribbon cables (use the kit's, find room for the slack)
The kit cables are **60 mm, with contacts on opposite sides at the two ends** (checked by the user, 2026-12-17). That's the right type for this layout: the carrier's connectors are under its PCB and the adapter's are on top, and both have their contacts on the PCB side. So the cable's contacts face up at the carrier and down at the adapter.
- With both boards jacks up and end to end, neither cable crosses the other, and the connectors line up within 0.1 mm. They only seem to cross when one board is upside down, which is the only way to see both sets of connectors at once.
- The mouths are only about 8 mm apart (HDMI 7.6, USB 8.6). With about 4 mm in each connector (est.), that leaves about 44 mm of slack per cable.
- **To do:** give the slack a path. Suggested: down through the gap between the boards, a flat loop under the carrier (15.9 mm free below its lowest part), and back up. Raise `ffc_gap` from 6 to about 10-12 so the bends aren't tight; the back row has about 11 mm spare at the current width. Add the loop as a keep-out in the clash check, clear of `KEEPOUT_usb_kb`.
- No sharp creases, above all in the HDMI one. Don't let the holder (task 1) block the gap or the latches.
- Ask whether the user has bench-tested HDMI and USB through the cables with the boards laid out like this.

## Task 3: front-corner deck screws (agreed with the user)
The two front-corner deck holes (u 8.3 and 273.7, v -195.5 in T) run off the deck's edge where its corners are chamfered. Move them inward, with their inserts.
- They come from `L['deck_ribs']`, the `ledge_front` ones. The hole is placed at `min(3.6, ext / 2)` from the wall in the base loop; those two ribs reach 20.8 mm in, so they can take a hole further in.
- The deck is solid in a 6 mm radius at u 20 and 262, v -195. Use that or closer to the wall, as long as the Ø5.5 countersink has steel all round it.
- Check: `deck_plate.dxf` should then have as many full circles as the report has deck screws (15 now, plus the holder's 2). Today two are cut open.

## Task 4: insert pockets (WAITING for the user's insert tests)
Some inserts felt tight in the test block, and the user is testing a few more. **Remind them:** the pocket sizes in the CAD are still the old straight ones, and the final case shouldn't be printed until their results are in. Then set `insert_m25` / `insert_m2` and add the taper if the tapered pockets won. Catalogue: M2.5 Ø3.86 × ≥ 4.4, M2 Ø3.0 × ≥ 3.9, 8° taper. A trial build with those sizes had no problems.

## Task 5: build, check, commit
Full `run()` with the clash check and lid sweep; the sweep should only show the hinge stop from 120°. Update the README and `docs/design-history.md`. Commit in steps, and ask before pushing.

## Not now
- **Closing magnets:** an idea only, with numbers in the README. Don't model it unless the user asks. Keep u 20 / 262, v -170 free.
- **Modos switch board:** dropped. Don't add it back.
- Still on hold: lid-to-base cabling, the panel's ribbon fold, power switch, light pipe (needs the battery board's LED positions).

## To measure on the real boards (calipers)
- Adapter: USB and HDMI shell height above the PCB (6.4 and 6.2 from the scan, ±0.3), PCB thickness (1.6), ribbon connector height.
- Carrier: the 40-pin header (9.0), the fan header (8.5 assumed) and the USB-C jack (3.3 assumed). The header sets the 10 mm standoffs, so check it before machining the heatsink block.
- The lid's Modos cut-outs are still drawn for the 3-button board; the user's has 4.
