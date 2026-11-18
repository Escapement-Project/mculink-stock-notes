# NXP's firmware V3.172 with each feature jumper, observed over USB (2026-10-20)

The Pro `N4PDLW9HYMBKE` and the standalone MCU-Link, both on NXP's firmware V3.172, one jumper at a
time, each fitted with USB unplugged. The standalone MCU-Link reports `QK7RM2VTX8D41` under NXP's
firmware and `CJ3E7A91C2` running Verge. `observe.py <serial> <label>` recorded `lsusb -v`, every
`DAP_Info` field and the replies to `DAP_Connect` and pin-control commands. The Pro's J7 was
disconnected. The standalone board was connected to an MSPM0L1306, which returned no DPIDR in any
run. We did not check its power; these observations did not need a responding target.

| state | product | interfaces |
| --- | --- | --- |
| Pro, none (`pro-none.txt`) | `MCU-LINK Pro (r1CF)` | 7: CMSIS-DAP v2 EP1, HID TRACE/POWER EP2, VCOM EP3 (notification 0x86), VCOM2 EP4 (0x87), LPCSIO EP5 |
| Pro, J14 VCOM off (`pro-j14.txt`) | `r18F` | 5: CMSIS-DAP v2 EP1, TRACE/POWER EP2, VCOM2 EP3 (notification 0x85), LPCSIO EP4 |
| Pro, J13 SWD off (`pro-j13.txt`) | `r14F` | 6: HID "MCU-LINK NXP POWER" EP1, VCOM EP2 (0x85), VCOM2 EP3 (0x86), LPCSIO EP4. No CMSIS-DAP interface at all |
| Pro, J15 USB-SIO off (`pro-j15.txt`) | `r1CB` | 6: CMSIS-DAP v2 EP1, TRACE/POWER EP2, VCOM EP3 (0x85), VCOM2 EP4 (0x86) |
| standalone, none (`plain-none.txt`) | `MCU-LINK (r0FB)` | 4: CMSIS-DAP v2 EP1, HID TRACE EP2, VCOM EP3 (notification 0x84) |
| standalone, J4 VCOM off (`plain-j4.txt`) | `r0BB` | 2: CMSIS-DAP v2 EP1, TRACE EP2 |
| standalone, J5 SWD off (`plain-j5.txt`) | `r07B` | 2: VCOM only. No CMSIS-DAP interface |

Results:

- Each jumper removes its function's interfaces entirely.
- J14 removes VCOM only; VCOM2 stays.
- The SWD jumper removes the CMSIS-DAP v2 interface on both boards, and the trace half of the
  Pro's TRACE/POWER HID. The product string still contains "CMSIS-DAP". With the interface gone,
  `DAP_Connect` cannot be sent at all, so the commands section in `pro-j13.txt` and `plain-j5.txt`
  is empty.
- NXP's firmware does not keep endpoint numbers fixed: it packs the data endpoints from EP1 up in
  interface order, and gives each CDC notification the next IN number, real (0x84, 0x85) or past the
  controller's EP5 (0x86, 0x87) as the count requires. All notification endpoints use interval 16.
- The "rXXX" in the product string encodes the straps: each jumper clears one bit (J14 and
  J4 0x040, J13 0x080, J5 0x080, J15 0x004), and the Pro's has 0x100 set.
- With no jumper fitted, NXP's firmware answered `DAP_Connect` default with SWD, and every sequence
  and `DAP_ResetTarget` with OK (`0a0001`: executed), on both boards.
