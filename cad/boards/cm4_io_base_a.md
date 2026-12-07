# Waveshare CM4-IO-BASE-A (+ USB HDMI Adapter)

Files from Waveshare (Waveshare's own files, unchanged):
- `cm4_io_base_a.step`: the base board 3D model (Open CASCADE export, 2021). It has the PCB and the main parts, but **not** the CM4 itself, the USB-C power jack, the M.2 connector, the CSI/DSI FPC connectors or the 6-pin USB FFC connector.
- `cm4_io_base_a.dwg`: Waveshare's 2D drawing (AutoCAD 2013, `AC1027`). It should show what the STEP leaves out. Not read yet: FreeCAD needs the ODA File Converter or LibreDWG (`dwg2dxf`) to open it.

The USB HDMI Adapter board has no model. Measure it, or flatbed-scan it, when it arrives.

## Numbers read from the STEP (its own coordinates, mm)
I read these with `tools/step_bbox.py` (pure Python: it takes the bounding box of each part's STEP points, so curved parts read slightly large). Check them against the model once it's open in FreeCAD.

PCB top face is z = 0; the PCB runs z -1.25..0.

| part | x | y | z | notes |
|---|---|---|---|---|
| PCB outline | -76.48 .. 8.28 | 0.12 .. 55.88 | -1.25 .. 0 | 84.8 × 55.8 |
| mounting holes Ø3.0 | -73.1, -15.1 | 3.5, 52.5 | | 58 × 49 grid, the Pi 4 pattern |
| CM4 holes Ø3.0 | -65.05, -17.05 | 12.15, 45.15 | | 48 × 33, the CM4 pattern |
| CM4 outline (derived) | -68.55 .. -13.55 | 8.65 .. 48.65 | ≈3.0 up | 55 × 40, on 2× Hirose DF40HC(3.0) (3 mm stack) |
| DF40 connectors | -54.85 .. -32.25 | 8.0..15.1 and 42.0..49.1 | | |
| HDMI0 (full size) | -2.52 .. 9.48 | 1.44 .. 16.44 | -2.3 .. 6.0 | +X edge, sticks out 1.2 |
| USB-A ×2 stacked | -7.80 .. 10.40 | 20.10 .. 35.10 | -3.0 .. 16.0 | +X edge; **plan: remove** |
| RJ45 | -10.92 .. 10.75 | 37.60 .. 53.73 | 0 .. 13.4 | +X edge; **plan: remove** |
| 40-pin header | -69.42 .. -18.84 | 50.07 .. 54.95 | -2.2 .. 9.0 | +Y edge, **9 mm tall** |
| microSD (TF1) | -76.94 .. -63.12 | 18.14 .. 32.59 | -3.35 .. -1.25 | bottom side, -X edge |
| H2 (bottom-side FPC conn.) | 2.87 .. 6.20 | 19.47 .. 35.73 | -3.56 .. -1.25 | under the USB stack. Probably the HDMI1 20-pin FFC; check |
| KEY1 | -11.08 .. -4.85 | 0.30 .. 9.30 | -3.87 .. 5.5 | -Y edge, near HDMI0 |
| M.2 standoff holes Ø4.2 | -57.48, -45.48 | 29.45 | | 2242 / 2230 positions; the M.2 is on the bottom side |

Bottom side: everything modelled is within 3.9 mm of the PCB bottom. An M.2 SSD needs more than that.
