# Inktop round 4 (CM4 carrier) -- your case, scaled

```
scale 1.17 (needs: lid depth (panel) 1.136, base depth 1.158, battery under hinge shelf 1.165)
  case 282.0 x 212.9 (+pin heads), closed about 31.6 mm at the front, 61.3 at the back
  caps planned 4.4 mm taller than the model (cap_extra); floor pocket under the keyboard 1.78 mm (floor left 2.90)
  detour -> battery gap 3.7   battery -> hinge shelf 0.42   panel front gap 5.94
  width squeeze 10.5 mm (middle x 0.950)   deck: battery gap 1.81, planned caps stand 0.49 above it
```

| item | value |
|---|---|
| scale | 1.17 |
| keyboard PCB bottom (w, below parting) | -19.61 |
| lid boards need (w) | 14.57 |
| lid skin plateau (w) | 18.38 |
| bezel | 268.8 x 185.9 x 1.5 |

## Keyboard plate mounts (M2.5 F-F hex standoffs, 4.5 mm AF)

Floor screws: M2.5 x 5 flat head from below. Thread = in the standoff; land = floor left between the cone and the standoff.

| hole | x | row | space under plate | standoff | boss (- = pocket) | thread | land | fitted |
|---|---|---|---|---|---|---|---|---|
| 0 | -66.8 | front | 5.8 | 6 mm | -0.2 | 2.7 | 0.8 | spare |
| 1 | -53.0 | front | 5.8 | 6 mm | -0.2 | 2.7 | 0.8 | yes |
| 2 | -37.6 | front | 5.8 | 6 mm | -0.2 | 2.7 | 0.8 | spare |
| 3 | +37.6 | front | 5.8 | 6 mm | -0.2 | 2.7 | 0.8 | spare |
| 4 | +53.0 | front | 5.8 | 6 mm | -0.2 | 2.7 | 0.8 | yes |
| 5 | +66.8 | front | 5.8 | 6 mm | -0.2 | 2.7 | 0.8 | spare |
| 6 | -66.8 | back | 13.0 | 12 mm | +1.0 | 2.5 | 1.0 | spare |
| 7 | -53.0 | back | 13.0 | 12 mm | +1.0 | 2.5 | 1.0 | yes |
| 8 | -37.6 | back | 13.0 | 12 mm | +1.0 | 2.5 | 1.0 | spare |
| 9 | +37.6 | back | 13.0 | 12 mm | +1.0 | 2.5 | 1.0 | spare |
| 10 | +53.0 | back | 13.0 | 12 mm | +1.0 | 2.5 | 1.0 | yes |
| 11 | +66.8 | back | 13.0 | 12 mm | +1.0 | 2.5 | 1.0 | spare |

Screws through the deck: 9.  Insert pockets are still the old straight ones: M2.5 3.60 x 4.5, M2 3.20 x 3.5.

## CM4 carrier (Waveshare CM4-IO-BASE-A), on posts from the floor

Components up, port edge (+X) toward the right wall, 40-pin header at the back. Placed at u 237.9, v -77.3 (board origin, T frame); PCB from y -75.6 to -20.1.

### Stack-up (deck underside down, mm)

| layer | thickness | w at its bottom |
|---|---|---|
| gap pad 1.5, compressed by 0.3 | 1.20 | -2.70 |
| copper heatsink 53 x 40 (to be machined/found) | 4.60 | -7.30 |
| CM4 module | 1.20 | -8.50 |
| DF40HC(3.0) stack | 3.00 | -11.50 |
| PCB top | | -11.50 |

- **Carrier posts: 4, printed with the case bottom**, 21.1 to 26.4 mm tall, M2.5 insert on top, on the Pi-pattern holes. The board is screwed down from above before the deck goes on; nothing hangs from the deck.
- 40-pin header (9.0) stays on: **1.0 mm** under the deck. HDMI0 6.0, KEY1 5.5, fan header 8.5 (assumed) are lower.
- Bottom side: deepest part is the M.2 socket (6.7 below the PCB, no SSD); lowest point z 20.6, floor 4.68: **15.9 mm** free below.
- 15.0 mm kept free left of the carrier for a right-angle USB-C plug.
- The Pi's deck post moved in front of the carrier (11.2 mm between the carrier and the detour).

### Right-side deck flange (one 90° bend down) and the USB HDMI Adapter

| item | value |
|---|---|
| sheet | 1.5, inside bend radius 1.5, K 0.44, bend allowance 3.39 |
| flange | 19.2 deep from the deck top, 60.5 long (along the wall) |
| flat flange past the bend | 16.2 |
| port cutouts -> bend tangent | 6.7 (min 2 × t = 3.0) |
| wall opening | flange length + 2 × 0.5, down to 19.8 below the deck top |
| adapter (measured, 55.8 × 22.95) | components up, PCB top 15.0 below the deck (min 11.3 for the cutouts), port edge 0.15 inside the flange; no mounting holes: clips into a platform on the case floor; the flange's port cutouts are open at the bottom and slide down over the ports |

Flat pattern: `deck_plate.dxf` (cuts only, no bend lines). Bend down 90°, inside radius 1.5, centre line **17.9 mm in from the flange's outer edge** on the flat sheet. Formed: `deck_plate.step`.

### FFC runs (carrier -> adapter)

| cable | connector mouth to mouth | sideways offset | shortest cable (+ 2 x 4 inserted) |
|---|---|---|---|
| HDMI1 20-pin 0.5 | 12.6 | +0.1 | 20.6 |
| USB 6-pin 1.0 | 13.6 | +0.1 | 21.6 |

The kit's 60 mm cables (contacts on opposite sides) are the right type. Slack loop, bends R3.0 or larger, kept free as `KEEPOUT_ffc_*`:

- HDMI1 20-pin 0.5: 52.0 mm outside the connectors, turns R3.0 and R4.6, lowest run 27.6 mm below the deck.
- USB 6-pin 1.0: 52.0 mm outside the connectors, turns R3.0 and R4.3, lowest run 27.0 mm below the deck.

### Cable keep-outs (in the clash check)

- `KEEPOUT_5v`: battery USB-A 1 (up-angle plug or pigtail) to a right-angle USB-C plug.
- `KEEPOUT_usb_kb`: pigtail from the desoldered USB-A pads, out of the bottom side between the M.2 socket and H2; from there to the keyboard is still open.
- `KEEPOUT_usb_glider`: same pads, back to the deck edge toward the hinge (the lid cabling is still on hold).

## Battery light pipe (LED position from a photo; the first comb fitted over the real LEDs)

- LEDs: 4, 4.1 apart, row centred at board x 66.5, y 104.5, running front to back at the front right corner of the board.
- Deck slot 22.0 x 7.0, corners R0.5, centred at u 110.2, v -74.4.
- Comb: `lightpipe_comb.dxf`, 3.0 mm clear acrylic, 18.5 x 23.6; feet 1.5 above the battery PCB, 3.3 wide with 0.8 between them.
- The comb's DXF and SVG are drawn 0.08 larger all round, for a 0.16 mm laser kerf. Cut on the line.
- Holder: `lightpipe_holder.stl`, already lying the way it prints. The flange needs support under that side.

## Power button and its LED (switch height measured, positions from a photo)

- Over the tact switch at board x 67.4, y 5.6 and the PLD LED at x 62.0, y 6.8.
- Deck slot 16.4 x 7.0, corners R0.5, centred at u 11.9, v -73.1.
- Above the deck: flange 0.60, button 1.15 at rest and 0.90 pushed (0.25 travel, assumed), LED pipe 0.90. The closed bezel is at 1.49.
- The button can rise 0.2 and drop 0.8 from its rest before its ear meets the holder.
- `power_pipes.dxf` / `.svg`: both pieces, 3.0 mm clear acrylic, drawn 0.08 larger all round for the kerf. Cut on the line.
- `power_holder.stl` lies the way it prints; the flange needs support under that side.

## Width room (mm that could come out, per constraint)

- lid: panel + bezel screws: 43.0
- back row: battery, post, CM4 carrier + adapter: 32.8
- keyboard/detour vs walls (1 mm clear): 21.2
- deck posts beside keyboard/detour: 35.4
- **taken: 10.5** (most 21.2)
