# esp32-c6-n4-devkit

A small KiCad carrier / breakout board for a compact **ESP32-C6 N4** board whose pins sit on a **1.27 mm pitch**.
It brings every pin out to breadboard-friendly **2.54 mm headers** (one 12-pin and one 16-pin row), so the
module can be plugged into a breadboard or wired with standard jumpers. The
[RFID lock sketch](https://github.com/Emirfs/arduino-sketches/tree/main/kilit_sistemi) in `arduino-sketches`
runs on this ESP32-C6 N4 board.

![PCB top view](docs/images/pcb_top.png)

<sub>Top copper (red), pads (gold) and net names, rendered from `esp32_c6_n4_devkit.kicad_pcb` by
[`tools/render_board.py`](tools/render_board.py). KiCad's own `kicad-cli` was not installed on the machine used
to prepare these images, so there is no KiCad-exported schematic/3D image yet (see below).</sub>

## Features

- 1.27 mm → 2.54 mm pitch adapter for all 28 pins of the ESP32-C6 N4 board.
- Pin order is kept 1:1 (J1 → J2, J3 → J4), so the silkscreen names on the module stay valid.
- Single-layer routing (F.Cu only, 0.2 mm tracks, no vias) — easy to make at home or order cheaply.
- Made with KiCad 10 (schematic + PCB). No firmware in this repo.

## Specifications

| Item | Value |
|---|---|
| Target module | ESP32-C6 N4 (4 MB flash) board with 1.27 mm-pitch pin rows, 16.5 mm apart |
| Inputs | J1: 1×12, J3: 1×16 pin header, 1.27 mm |
| Outputs | J2: 1×12, J4: 1×16 pin header, 2.54 mm |
| Copper | 1 layer (F.Cu), 82 track segments, 0.2 mm width, 1.6 mm board thickness |
| Power pins | +5V, 3V3, GND (passed through, no regulator on this board) |

## Pinout

Generated from the board file (`python tools/render_board.py`). J2 mirrors J1 and J4 mirrors J3 pin for pin.

| Pin | J1 → J2 (12-pin) | J3 → J4 (16-pin) |
|---|---|---|
| 1 | GND | GND |
| 2 | 3V3 | +5V |
| 3 | CWD | 3V3 |
| 4 | LCK | D15 |
| 5 | TA0 | D14 |
| 6 | TA1 | D+ (USB) |
| 7 | TA2 | D- (USB) |
| 8 | TA3 | D8 |
| 9 | U0TXD | D7 |
| 10 | U0RXD | D6 |
| 11 | D9 (BOOT) | D5 |
| 12 | EN | D4 |
| 13 | | D3 |
| 14 | | D2 |
| 15 | | D1 |
| 16 | | D0 |

Net names follow the module's silkscreen. On this module `Dn` equals `GPIOn` (D9 = GPIO9 = BOOT strap,
D12/D13 = USB D-/D+, U0TXD = GPIO16, U0RXD = GPIO17).

## Bill of materials

| Ref | Qty | Part | Footprint |
|---|---|---|---|
| J1 | 1 | 1×12 pin header, 1.27 mm | `Connector_PinHeader_1.27mm:PinHeader_1x12_P1.27mm_Vertical` |
| J3 | 1 | 1×16 pin header, 1.27 mm | `Connector_PinHeader_1.27mm:PinHeader_1x16_P1.27mm_Vertical` |
| J2 | 1 | 1×12 pin header, 2.54 mm | `Connector_PinHeader_2.54mm:PinHeader_1x12_P2.54mm_Vertical` |
| J4 | 1 | 1×16 pin header, 2.54 mm | `Connector_PinHeader_2.54mm:PinHeader_1x16_P2.54mm_Vertical` |

All footprints come from the standard KiCad libraries.

## Files

| File | Contents |
|---|---|
| `esp32_c6_n4_devkit.kicad_pro` | KiCad project |
| `esp32_c6_n4_devkit.kicad_sch` | schematic |
| `esp32_c6_n4_devkit.kicad_pcb` | PCB layout |
| `tools/render_board.py` | Pillow preview renderer + pinout table (not a fabrication output) |

Open `esp32_c6_n4_devkit.kicad_pro` in **KiCad 10** (the files use the KiCad 10 format).

## Status / before ordering

- The board has **no `Edge.Cuts` outline yet** — draw the outline before generating Gerbers.
- Run ERC and DRC, and check the 1.27 mm header positions against your module with a caliper.
- With KiCad installed you can export proper images:
  `kicad-cli sch export svg esp32_c6_n4_devkit.kicad_sch -o docs/images` and
  `kicad-cli pcb render esp32_c6_n4_devkit.kicad_pcb -o docs/images/pcb_3d.png`.

## License

This is a **hardware design**, so it is released under the
[CERN Open Hardware Licence Version 2 – Permissive](LICENSE) (CERN-OHL-P-2.0) instead of a software licence.
CERN-OHL is written for physical designs: it covers the schematic and layout sources as well as boards made
from them, and handles hardware-specific terms (manufacturing, "products", source location). The permissive
variant is the hardware counterpart of Apache/MIT: you may use, modify, make and sell boards, including in
closed products, as long as the licence and copyright notices are kept. The helper script in `tools/` is
covered by the same licence.

Copyright 2026 Emir Furkan Sarı
