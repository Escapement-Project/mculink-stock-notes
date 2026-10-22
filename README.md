# mculink-stock-notes

What NXP's stock CMSIS-DAP firmware for the MCU-Link does, as seen from outside: over USB, on
the SWD wire, and through NXP's own host tools. The Escapement Project's firmware, mculink-verge, replaces it,
and these notes are what that work learned about the firmware it replaces.

Everything here was observed on running units. Nothing comes from reading NXP's firmware image,
and every entry says how it was observed.

- [identity.md](identity.md): how stock identifies itself over USB, in `DAP_Info`, and to vendor
  commands.
- [updating.md](updating.md): the bootloader, with the ISP jumper and without it.
- [wire.md](wire.md): the SWD clock stock puts on the wire against the one asked for, and where it
  misreads.
- `pro-2026-10-20/`: the MCU-Link Pro on stock V3.172: its USB configuration, its CDC notification
  endpoints, and loopbacks through both of its serial ports. Descriptors from `lsusb -v`, traffic
  from usbmon.
- `jumpers-2026-10-20/`: both boards on stock V3.172 with each feature jumper fitted in turn:
  descriptors, every `DAP_Info` field, and the replies to the pin-moving commands.
- `endpoint-status-2026-10-20/`: what the Pro answers about an endpoint its controller does not
  have.

The units were a plain MCU-Link and an MCU-Link Pro, both on stock V3.172 as LinkServer installs
it. The scripts in each directory are the ones that took the observations. `observe.py` uses
mculink-verge's `tools/dap.py`, from a checkout beside this one.

## Licence

Apache-2.0, in `LICENSE`.
