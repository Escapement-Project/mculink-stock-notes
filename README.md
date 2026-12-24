# mculink-stock-notes

What NXP's CMSIS-DAP firmware for the MCU-Link does over USB, on the SWD wire and through NXP's
host tools. These notes call it stock. We wrote them while building `mculink-verge`, our
replacement firmware.

If you have an MCU-Link and want to know what Verge would change,
[Verge's page](https://escapement-project.github.io/verge/) says it more simply.

Everything here was observed on running probes. Nothing comes from reading NXP's firmware image,
and every entry says how it was observed.

- [identity.md](identity.md): how stock identifies itself over USB, in `DAP_Info`, and to vendor
  commands.
- [updating.md](updating.md): the bootloader, with the ISP jumper and without it.
- [wire.md](wire.md): SWD clocks measured and asked for, where stock misreads, and V3.174's
  SWD and JTAG clocks.
- [serial.md](serial.md): the Pro's two serial ports, looped back, on V3.172 and V3.174.
- `pro-2026-10-20/`: the MCU-Link Pro on V3.172: its USB configuration, its CDC notification
  endpoints, and loopbacks through both of its serial ports. Descriptors from `lsusb -v`, traffic
  from usbmon.
- `jumpers-2026-10-20/`: both boards on V3.172 with each feature jumper fitted in turn:
  descriptors, every `DAP_Info` field, and replies to pin-control commands.
- `endpoint-status-2026-10-20/`: the Pro's responses to requests for an endpoint beyond its
  controller's supported range.
- `vendor-ids-2026-11-03/`: the Pro on V3.174, answering every vendor command id.
- `jlink-2026-11-28/`: the Pro on the J-Link firmware that LinkServer ships: its USB interfaces,
  request latency against Verge's, and SEGGER's own update as USB shows it.

The CMSIS-DAP observations cover a standalone MCU-Link and an MCU-Link Pro running V3.172 from
LinkServer, and the Pro later on V3.174. The observation directories include the scripts used
to record their results.
`observe.py` uses mculink-verge's `tools/dap.py`, from a checkout beside this one.

## Licence

Apache-2.0, in `LICENSE`.
