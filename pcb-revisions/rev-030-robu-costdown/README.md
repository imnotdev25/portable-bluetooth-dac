# Rev 030 · Robu.in BOM cost-down revision

Derived from [Rev 029](../rev-029-power/) to replace costly or unavailable power/supervisor ICs with verified **in-stock [robu.in](https://robu.in/) parts** and add direct `Robu_SKU`, `Robu_Stock`, `Robu_Unit_INR`, and `Robu_URL` columns to [bom.csv](bom.csv), while keeping the main DAC (`U5 = PCM5102APWR`), `U6 = TPA6138A2PWR`, `U8 = STM811TW16F`, `U1 = TP4056 ESOP-8`, `U2 = DW01A`, and `U4 = ESP32-WROOM-32E` unchanged on the 65 × 35 mm two-layer board.

**Engineering prototype on hold — keep R48 unpopulated (`DNP`) and verify on a current-limited simulator before battery testing.**

[KiCad project](portable-dac-a3.kicad_pro) · [BOM with Robu links](bom.csv) · [Placement](verification/placement.csv) · [Copper measurements](verification/copper.txt) · [Top 3D render](verification/top.png) · [Bottom 3D render](verification/bottom.png)

## IC substitutions (Robu.in)

| Ref | Rev 029 part | Rev 030 Robu.in substitute | Robu SKU | Unit INR (incl. GST) | Stock (checked 2026-12-22) | Engineering notes |
| --- | --- | --- | --- | --- | --- | --- |
| `U5` | `PCM5102APWR` | **Kept unchanged (`PCM5102APWR`)** | `Search` | — | Verify on Robu | Main DAC preserved verbatim per request (`https://robu.in/?s=PCM5102APWR&post_type=product`). |
| `U3` | `TPS63001DRCR` (Not listed on Robu) | **`TPS631000DRLR`** (`SOT-583-8`) + `R65` (`560k 1%`), `R66` (`100k 1%`), `L1` (`SWPA6045S1R0NT`, `1.0 µH`), `C32, C33` (`22 µF X7R 10 V 0805`) | `R216325` | ₹58.00 (+₹26.41 supporting passives) | In Stock | Adjustable buck-boost (`Vref = 0.5 V`): `VOUT = 0.5 × (1 + 560/100) = 3.300 V` (1% corners `3.245–3.357 V`), `1.5 A` continuous / `2 A` peak switch current. |
| `U10` -> `Q6, Q7` | `TPS22919DCKR` (Not listed on Robu) | Discrete high-side load switch: `Q6` (`AO3401A`, P-FET `SOT-23`) + `Q7` (`2N7002`, N-FET `SOT-23`) + `R62` (`100k`), `R63` (`10k`), `C47` (`100n`), `R64` (`10k` QOD) | `R233544` / `R193161` | ₹7.82 total (`Q6+Q7+passives`) | In Stock | Replaces `TPS22919` on `AUDIO_3V3`: `AUDIO_EN` high turns `Q7` on -> `AUDIO_GATE_N` -> `R63`/`C47` soft-start (`τ ≈ 1 ms`) pulls `Q6` gate low (`V3V3 -> AUDIO_3V3`); `R64` discharges `AUDIO_3V3` when off. |
| `U7` | `MCP6541T-I/OT` (`SOT-23-5`, ₹59.00) | **`LMV331ILT`** (`SOT-23-5`) + `R67` (`100k` pull-up) | `R187182` | ₹27.00 (+₹0.29 pull-up) | In Stock | Open-drain comparator replaces push-pull `MCP6541T-I/OT` (~54% comparator IC savings) with `R67` (`100k`) pull-up from `SYS` to `UV_OK`. |

Retained ICs verified In Stock on Robu: `U6 = TPA6138A2PWR` (`R225974`, ₹44.00), `U8 = STM811TW16F` (`R180006`, ₹50.00), `U1 = TP4056 ESOP-8` (`R192496`, ₹27.00), `U2 = Pingjing DW01A` (`1086455`, ₹4.19). Note that `D5, D7, D8` (`PESD5V0S1BA`, `R191293`) show OOS on Robu, and their BOM row notes the In Stock alternate `SLPESDR0561D` (`R192946`, ₹2.68).

## BOM summary

- **Total BOM entries**: `110` (`108` PCB placements, `RT1` remote NTC thermistor, `R48` DNP).
- **Direct priced rows (`106` items)**: **₹798.62** incl. GST (single-unit Robu prices; `U5`, `D3`, `D6` linked via Robu search URLs and `J6` marked `Owned`).
- **Stock breakdown across 110 rows**: `98` `In Stock`, `3` `PESD5V0S1BA` (`R191293` OOS with `SLPESDR0561D R192946` alternate noted), `2` `Pack of 10` (`SW1/SW5`), `1` `Slkor alt` (`D4`), `6` `Verify ...` (`U4` N4 OOS / N8 & N16 In Stock, `Q1` SOT-23-6 In Stock vs TSSOP-8, `U5`, `D3`, `D6`, `J6`).

## Verification (`tools/test.sh`)

All automated checks passed after final PCB edits:

- **ERC** (`kicad-cli sch erc --exit-code-violations --severity-all`): `0` errors, `0` warnings.
- **DRC** (both saved zones and `--refill-zones` with `--all-track-errors --schematic-parity --severity-all`): `0` violations, `0` unconnected items, `0` schematic parity issues.
- **Board geometry & connectivity (`tools/inspect_board.py`)**: `65.0 × 35.0 mm` outline, `86` vias (`0.55 / 0.30 mm`), `0` on-pad via drills, all 18 checked power/I2S/audio/control nets in `1` connected group (`I2S_BCK = 8.73 mm`).
- **Copper continuity (`verify_signal_copper.py`)**: `PASS: 46 signal nets` across both audio chains, flash/USB controls, `SW_L1`/`SW_L2`, `REG_FB`, `AUDIO_GATE`/`AUDIO_GATE_N`, and `L1`.
- **Power & BOM check (`tools/power_check.py`)**: `110` BOM rows (`R48` DNP, `108` placed), all rows have `https://robu.in/` URLs, `V3V3 = 3.300 V` nominal (`3.245–3.357 V` 1% divider corners), NTC `80%/45%` corners `4.64–5.80 °C` / `40.86–42.28 °C`.
- **Firmware unit tests**: `test_power_button.c` & `test_status_led.c` passed.
