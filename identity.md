# How NXP's firmware identifies itself

NXP's CMSIS-DAP firmware V3.172, on the standalone MCU-Link and on the MCU-Link Pro, and V3.174 on
the Pro for the vendor commands. Each entry says how it was observed: over USB with descriptors
(`lsusb -v`), with `DAP_Info`, or by sending a command and reading the reply.

## USB

- **VID:PID `1fc9:0143`** on both boards while the firmware runs (`lsusb`). The bootloader uses
  another VID:PID (see [updating.md](updating.md)).
- **The serial is NXP's 13-character string**, for example `QK7RM2VTX8D41` and `N4PDLW9HYMBKE`
  (`lsusb -v`, `DAP_Info` 0x03).
- **The USB product string carries the straps.** The standalone board says
  `MCU-LINK (r0FB) CMSIS-DAP V3.172` and the Pro `MCU-LINK Pro (r1CF) CMSIS-DAP V3.172`. The `rXXX`
  is the straps as a number: each feature jumper clears one bit, and the Pro has 0x100 set
  (`jumpers-2026-10-20/`).
- **The Pro reports `bcdDevice` 3.37** and runs at high speed (`pro-2026-10-20/lsusb-v.txt`).
- **The CMSIS-DAP v2 interface is named after the product**, for example `MCU-LINK (r0FB)
  CMSIS-DAP V3.172`. A host looking for CMSIS-DAP has to match on the part of the name the
  specification requires (`lsusb -v`).
- **Interfaces and endpoints depend on the board and on the jumpers.** The tables are in
  `pro-2026-10-20/README.md` and `jumpers-2026-10-20/README.md`.

## `DAP_Info`

On the standalone board `QK7RM2VTX8D41`, read field by field over the bulk interface
(`jumpers-2026-10-20/plain-none.txt`, which has the raw replies):

| field | NXP's firmware answers |
| --- | --- |
| 0x01 vendor | `NXP Semiconductors` |
| 0x02 product | `MCU-Link CMSIS-DAP V3.172`, without the straps the USB string carries |
| 0x03 serial | the USB serial |
| 0x04 protocol version | `2.1.1` |
| 0x05 to 0x08, the target strings | empty |
| 0x09 firmware version | `3.172` |
| 0xF0 capabilities | `37 01` |
| 0xF1 test domain timer | 150 MHz |
| 0xFD SWO trace buffer | 4096 bytes |
| 0xFE packet count | 8 |
| 0xFF packet size | 512 |

All the fields as both boards answered them, with each jumper fitted, are in
`jumpers-2026-10-20/*.txt`.

V3.174, on the standalone board on 2026-11-14 (`dap.py info`), answered the same packet count and
size, protocol version and capabilities.

## Vendor commands

Each sent over the bulk interface and its reply read back: V3.172 on 2026-10-20, and V3.174 on the
Pro on 2026-11-03, every id from `80` to `9F` with nothing after it
(`vendor-ids-2026-11-03/`).

| sent | V3.172 answers | V3.174 on the Pro answers |
| --- | --- | --- |
| `80` | `80 00 01 0f` | `80 00 01 11` |
| `81` | `81 00 01` | `81 00 01` |
| `81 01` | `81 00 01`, then the probe restarts into its bootloader: see [updating.md](updating.md) | not sent |
| `82` | `82`, with nothing after it (on the Pro) | `82 00 01` |
| `83` to `9F` | not sent | the id, with nothing after it |

None of them is documented, and no host here needs `80` or `81`. On V3.174, `DAP_Info` answered
normally after every one of them. The replies change between releases: `82` gained a payload in
V3.174. A host that sends `82` to tell NXP's firmware from another firmware has to check what the
reply says, not how long it is.
