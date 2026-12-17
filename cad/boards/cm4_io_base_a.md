# Waveshare CM4-IO-BASE-A (+ USB HDMI Adapter)

Files from Waveshare (Waveshare's own files, unchanged):
- `cm4_io_base_a.step`: the base board 3D model (Open CASCADE export, 2021). It has the PCB and the main parts, but **not** the CM4 itself, the USB-C power jack, the M.2 connector, the CSI/DSI FPC connectors or the 6-pin USB FFC connector.
- `cm4_io_base_a.dwg`: Waveshare's 2D drawing (AutoCAD 2013, `AC1027`): an Altium PCB export with one block per footprint. Read 2026-12-07 after converting with the ODA File Converter (`~/appimage/ODAFileConverter_QT6_lnxX64_11dll.AppImage`; it needs an X display: `DISPLAY=:0 … <in_dir> <out_dir> ACAD2018 DXF 0 1 "*.dwg"`).

The USB HDMI Adapter is in `cm4_usb_hdmi_adapter.step`, measured from scans (2026-12-17); its dimensions are in `parts.py`, `PARTS['hdmi_ad']`.

**Checked against the real board (scan, 2026-12-17):** all 8 mounting holes agree within 0.2 mm, and so do the ribbon connectors, M.2 socket and microSD. The CR1220 holder in the DWG is not fitted. There is also a 4R7 inductor on the bottom that neither file models (about 6.5 mm square, lower than the M.2 socket).

## Numbers read from the STEP (its own coordinates, mm)
First read with `tools/step_bbox.py`, then **checked in FreeCAD 1.1.4 on the real solids (2026-12-07)**; corrected rows are marked ✔. The board frame in `parts.py` (`PARTS['cm4']`) is this STEP frame, unchanged.

PCB top face is z = 0; the PCB runs z -1.25..0.

| part | x | y | z | notes |
|---|---|---|---|---|
| PCB outline | -76.48 .. 8.28 | 0.12 .. 55.88 | -1.25 .. 0 | 84.8 × 55.8 |
| mounting holes Ø3.0 | -73.1, -15.1 | 3.5, 52.5 | | 58 × 49 grid, the Pi 4 pattern |
| CM4 holes Ø3.0 | -65.05, -17.05 | 12.15, 45.15 | | 48 × 33, the CM4 pattern |
| CM4 outline (derived) | -68.55 .. -13.55 | 8.65 .. 48.65 | ≈3.0 up | 55 × 40, on 2× Hirose DF40HC(3.0) (3 mm stack) |
| DF40 connectors (H4) ✔ | -54.85 .. -32.25 | 9.89 .. 47.22 (two) | 0 .. 2.90 | the 14.4 mm z from step_bbox was a control-point artifact |
| HDMI0 (full size) | -2.52 .. 9.48 | 1.44 .. 16.44 | -2.3 .. 6.0 | +X edge, sticks out 1.2 |
| USB-A ×2 stacked | -7.80 .. 10.40 | 20.10 .. 35.10 | -3.0 .. 16.0 | +X edge; **plan: remove** |
| RJ45 | -10.92 .. 10.75 | 37.60 .. 53.73 | 0 .. 13.4 | +X edge; **plan: remove** |
| 40-pin header | -69.42 .. -18.84 | 50.07 .. 54.95 | -2.2 .. 9.0 | +Y edge, **9 mm tall** |
| microSD (TF1) | -76.94 .. -63.12 | 18.14 .. 32.59 | -3.35 .. -1.25 | bottom side, -X edge |
| H2 (bottom-side FPC conn.) | 2.87 .. 6.20 | 19.47 .. 35.73 | -3.56 .. -1.25 | under the USB stack. Probably the HDMI1 20-pin FFC; check |
| KEY1 ✔ | -9.52 .. -5.92 | 0.30 .. 9.30 | -2.95 .. 5.5 | -Y edge, near HDMI0 |
| M.2 standoff holes Ø4.2 | -57.48, -45.48 | 29.45 | | 2242 / 2230 positions; the M.2 is on the bottom side |
| U10 ✔ | -68.89 .. -63.95 | 3.86 .. 6.96 | -2.35 .. -1.25 | bottom side |
| USB stack pegs Ø2.4 ✔ | -6.2, -0.5 | 20.95, 34.15 | | free once the stack is desoldered |
| RJ45 pegs Ø3.3 ✔ | -0.76 | 40.03, 51.46 | | free once the RJ45 is desoldered |

Bottom side ✔: in the STEP the deepest part is H2, 3.56 below the PCB top. **But the M.2 socket (DWG, below) is 6.7 mm tall, so the real bottom side reaches 7.95 below the PCB top.**

## Parts only in the DWG (STEP frame, mm)
The DWG registers to the STEP with **DXF = STEP + (436.134, 224.680)**, no rotation or mirror: the four Pi-pattern holes and both M.2 holes agree to 0.001. x/y are the footprint silkscreen extents. The DWG is 2D, so heights are **assumed** from typical parts (marked z?), except where noted.

| part | side | x | y | z | notes |
|---|---|---|---|---|---|
| USB-C power (`USB_TYPE_C_16PIN`) | top | -77.96 .. -72.33 | 40.27 .. 49.26 | 0 .. 3.3 z? | -X edge, sticks out 1.5 |
| fan header (`SIP4_2510`) | top | -76.30 .. -68.11 | 6.64 .. 16.33 | 0 .. 8.5 z? | 2.54 pitch, 4 pin |
| 15-pin 1.0 mm FFC (CSI/DSI) | top | -75.98 .. -71.13 | 17.80 .. 39.85 | 0 .. 2.5 z? | -X edge |
| 15-pin 1.0 mm FFC (CSI/DSI) | top | -69.34 .. -47.29 | 0.55 .. 5.40 | 0 .. 2.5 z? | -Y edge |
| 15-pin 1.0 mm FFC (CSI/DSI) | top | -40.90 .. -18.85 | 0.55 .. 5.40 | 0 .. 2.5 z? | -Y edge |
| **HDMI1 20-pin 0.5 mm FPC** | bottom | 0.36 .. 7.29 | 19.85 .. 35.35 | -3.56 .. -1.25 | +X edge; this is H2 in the STEP (confirmed) |
| **USB 6-pin 1.0 mm FFC** | bottom | -0.55 .. 7.37 | 2.63 .. 15.13 | -3.5 .. -1.25 z? | +X edge, under HDMI0 |
| M.2 socket (`91302-xx-067`) | bottom | -19.11 .. -9.82 | 18.50 .. 40.45 | -7.95 .. -1.25 | 6.7 mm tall (part number); centre x -15.45 |
| CR1220 holder (RTC), **not fitted on the real board** | bottom | -51.70 .. -36.74 | 0.14 .. 15.04 | -5.45 .. -1.25 z? | |
| DIP switch | top | -8.43 .. -7.01 | 1.04 .. 8.54 | | under KEY1's footprint area |

The two FFCs for the USB HDMI Adapter both leave the **+X edge on the bottom side**. An M.2 SSD needs more than that.
