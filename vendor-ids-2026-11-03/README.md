# The vendor command range of NXP's firmware, observed over USB (2026-11-03)

The MCU-Link Pro `N4PDLW9HYMBKE` on NXP's firmware V3.174, the release LinkServer ships, flashed
from its `probe_firmware` directory. `vendor_ids.py <serial>` sends each id from `80` to `9F` alone
over the CMSIS-DAP v2 bulk interface, then `DAP_Info` 0x09 to check the next reply still belongs to
the next command. `81 01`, which restarts NXP's firmware into its bootloader, is not sent. Output is
in `vendor-ids.txt`.

- `80` answers `80 00 01 11`, `81` answers `81 00 01`, and `82` answers `82 00 01`.
- Every id from `83` to `9F` comes back alone, with nothing after it.
- `DAP_Info` answered with the firmware version after every id, so none of them left the reply
  stream out of step.

V3.172 on the same probe answered `82` with nothing after it (2026-10-20, `identity.md`).
