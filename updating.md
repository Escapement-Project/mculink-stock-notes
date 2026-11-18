# Getting NXP's firmware into its bootloader, and back out

Each entry says how it was observed: on USB (`lsusb`, enumeration), in a usbmon recording of NXP's
LinkServer updating a probe, or by running NXP's tools.

## With the ISP jumper

- **The ISP jumper, fitted before the probe is plugged in, brings up the ROM bootloader** instead
  of the firmware. Seen on USB as the VID:PID the probe enumerates with:

  | state | VID:PID |
  | --- | --- |
  | ROM bootloader | `1fc9:0021` |
  | ROM bootloader, MCU-Link mini | `1fc9:0022` |
  | running the firmware | `1fc9:0143` |

- **With the jumper still fitted, a reset returns the probe to the bootloader.** So the sequence to
  flash is: fit the jumper, plug in, flash, unplug, remove the jumper, plug in.
- **`rblhost` addresses a probe by VID:PID alone**, so only one probe may be in the bootloader at
  a time (`rblhost --usb 0x1fc9,0x0021`).
- **A verifying read-back has to stop at the last fully written page.** Erased flash on this part
  has no valid ECC, so a read past the image fails with `FLASH Driver: ECC Error` and the bootloader
  drops off the bus. Round the length down to a multiple of 512 (`rblhost read-memory`).

## Without the jumper

- **NXP's firmware restarts into its bootloader when asked.** A usbmon recording of LinkServer's own
  `probe <serial> update` shows vendor command `81 01`, answered `81 00 01`, then `DAP_Disconnect`.
  The probe drops off the bus about 2.1 s later and enumerates as `1fc9:0021` about 0.3 s after
  that. Sending the same two commands from our own host does the same, with no jumper and no hands.
- **The jumper-free update arrived in V3.122**, according to Erich Styger's MCU on Eclipse blog
  (2024-05-11). Only V3.172 was observed here.
- **After flashing, `rblhost reset` returns the probe to its firmware**, not to the bootloader
  again.
- **LinkServer's update needed `-i <install>/MCU-LINK`** on an install that keeps the firmware
  images there rather than in `MCU-LINK_installer`. Its flashing step then failed:
  its bundled libraries broke `/bin/bash` (`undefined symbol: rl_trim_arg_from_keyseq`), leaving
  the probe in the bootloader for another tool to flash.
