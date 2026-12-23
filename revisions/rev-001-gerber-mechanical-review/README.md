# Portable Bluetooth DAC · Preliminary mechanical Gerbers

**Review only. Do not send these files to fabrication.** This is an unrouted 72 × 44 mm carrier concept for the owned ESP32 breakout and an off-board 1S battery. The starting rectangle comes from the [PCB outline study](../pcb-outline.md). The compact bare-WROOM branch is a separate geometry.

| File | Use |
|---|---|
| [Profile Gerber](portable-dac-A2-review-profile.gbr) | One closed rectangular perimeter for fit and scale checks. Dimensions are measured on the line center, 72 × 44 mm. |
| [Mechanical overlay Gerber](portable-dac-A2-review-mechanical-overlay.gbr) | Optional overlay with nominal breakout, USB-C, headphone, service and button reservations plus RF hatching. These are drawing objects. |
| [KiCad starter board](portable-dac-A2-review.kicad_pcb) | Editable mechanical starting point. The perimeter is on Edge.Cuts. The reservations are drawings on Dwgs.User. |

Load both Gerbers in a local viewer, turn on the profile and toggle the overlay as needed. They share a top-view origin at the lower-left outline corner, use millimetres, and increase X rightward and Y upward. The equivalent KiCad auxiliary origin is at (50, 94) mm, with the board drawing's Y axis downward. The Gerbers were written directly as geometric Gerber X2 files from the same coordinates as the starter board. Use the edited native board and its export job for a future fabrication release.

## Assumed geometry

| Reservation | Gerber centerline bounds, mm | Meaning |
|---|---|---|
| Host board | X 0–72, Y 0–44 | Rectangular size trial, corner shape and mounting system still open. |
| Breakout | X 0–52, Y 8–36 | 52 × 28 mm allowance for unknown breakout. Measure body, actual antenna, headers and cable path. |
| RF planning area | X 0–15 across carrier width | Hatched reservation only. Align the real antenna with the left edge or beyond it and size the clearance from the actual antenna position, enclosure and conductor geometry. |
| USB-C | X 60–72, Y 32–42 | Right-edge allowance for the reused receptacle. Anchors, contacts and board-edge setback are pending. |
| Female headphone socket | X 57–72, Y 2–14 | Right-edge allowance for J3, Robu SKU 81510. Final geometry and TRS sleeve contact are pending. |
| UART access | X 19–31, Y 36–44 | Header, mating cable and BOOT/RESET access allowance. |
| Power / Pair | X 35–47, Y 36–44 | User-control allowance. Actuator and mounting details pending. |

The KiCad file uses a provisional four-layer setup and 1.6 mm nominal thickness as editing defaults. Copper, pads, routable nets, solder mask, paste, silkscreen, drills, cutouts and manufacturing specifications are absent from this review set. The RF drawing is an allowance, so convert the qualified antenna clearance into actual board rules during layout.

## Geometry verification

Gerbonara 1.5.0 independently parsed both layers. The profile contains four connected segments that close at 72 × 44 mm. All 29 overlay segments were compared against the KiCad drawing coordinates after applying the origin and Y-axis transform. KiCad ERC and DRC remain pending.

## Before fabrication

1. Measure the owned ESP32 breakout and its headers. Check its power input, UART sharing, antenna orientation and enclosure clearance. Establish pack, harness, fuse, panel and mounting geometry.
2. Obtain manufacturer drawings or map the physical USB-C receptacle and Robu J3. Verify USB-C CC, VBUS and GND continuity in both orientations. Verify J3's pad mapping and ground return with a fully inserted stereo TRS plug. Trial-fit both connectors against their footprints.
3. Select the baseline or salvaged power circuit and qualify the battery and protection path. For salvage, confirm IC identities, electrical limits, charge current, thermal behavior and USB/system power handoff. Complete the sourcing BOM.
4. Capture the native schematic and run ERC. Assign verified footprints, place and route the PCB, enforce keepouts and verify connectivity, return paths, power routing, mechanical fit and DRC.
5. Export fresh manufacturing Gerbers and drill/slot data from the verified EDA project. Review the complete output in an independent CAM viewer. Lock the stackup and assembly data before approving a fabrication release.

[Gerber format reference](https://www.ucamco.com/en/gerber/downloads)
