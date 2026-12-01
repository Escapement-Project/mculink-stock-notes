# J-Link firmware on the MCU-Link Pro

On 28 November 2026 we installed `Firmware_J-Link-MCU-Link_240702.s19` from Linux LinkServer
26.9.130 on an MCU-Link Pro. NXP's `program_JLINK` reported a successful flash. The Pro's J7 target
header was disconnected. A standalone MCU-Link was connected to J3, the Pro's own debug header.

The Pro started in Verge build `a6eb507`. `verge isp enter --stock` sent it to the ROM bootloader
without the ISP jumper. After the flash, `verge isp reset` booted J-Link. The command returned
status 1 because the Pro came back with a USB ID that Verge did not recognise.

We entered ISP again with J4 fitted and used `verge isp flash --file` to restore the original
Verge image. After removing J4 and reconnecting USB, `verge list` reported build `a6eb507` on the
Pro again.

The SHA-256 of the S-record shipped with LinkServer was
`737ea6e2d745821291e487deb03bf27fbd86345e69a8d0deaac84160f51913f5`.

## USB

The Pro enumerated at 480 Mbit/s as `1366:1060`, manufacturer `SEGGER`, product `J-Link`, and device
release `1.00`. Its one configuration described two CDC-ACM serial functions and one J-Link bulk
interface. Linux's `cdc_acm` driver bound to both serial functions. The [USB descriptor
capture](lsusb-v.txt) omits the unit's serial number.

| Function | Interface | Bulk OUT | Bulk IN | Interrupt IN |
| --- | --- | --- | --- | --- |
| First serial port | 0, 1 | `0x01` | `0x81` | `0x82` |
| Second serial port | 2, 3 | `0x02` | `0x83` | `0x84` |
| J-Link | 4 | `0x03` | `0x85` | |

The J-Link bulk endpoints advertise 512-byte packets. The version query returned
`J-Link MCU-Link V1 compiled Jul  2 2024 09:27:45`. The hardware version query returned `10000`.
The legacy capability mask was `0xb8ea5a33`. The target interface mask was `0x00000003`, which
advertises JTAG and SWD. The probe reported 3300 mV for VTref with J7 open.

## USB request latency

[observe.py](observe.py) uses PyUSB to send each request and check every reply. Each run discards
ten warm-up requests and times 200 requests with one outstanding at a time. The clock runs on the
host and includes the USB transfers and the Python call. The device descriptor uses the same
standard USB control request in both firmwares. `GetCaps` sends one byte on bulk OUT and reads
four bytes on bulk IN. The J-Link queries follow [probe-rs's J-Link driver](https://github.com/CordlessCoder/probe-rs/blob/fc3d3095f3f05c18c366e00ac180646f87aed786/probe-rs/src/probe/jlink/mod.rs).

| Firmware | Request | Run | Median (µs) | p95 (µs) |
| --- | --- | ---: | ---: | ---: |
| Verge `a6eb507` | Device descriptor | Before swap | 374.8 | 451.9 |
| J-Link `240702` | Device descriptor | 1 | 374.8 | 451.5 |
| J-Link `240702` | Device descriptor | 2 | 374.9 | 452.4 |
| J-Link `240702` | Device descriptor | 3 | 374.8 | 423.6 |
| J-Link `240702` | `GetCaps` | 1 | 71.4 | 98.5 |
| J-Link `240702` | `GetCaps` | 2 | 71.6 | 91.5 |
| J-Link `240702` | `GetCaps` | 3 | 71.8 | 92.1 |
| Verge `a6eb507` | Device descriptor | After restore | 374.7 | 453.5 |

To repeat a run, use `lsusb` to get the Pro's bus and device numbers, then pass them in decimal
to `uv run observe.py BUS DEVICE`. Add `--usb-only` to time just the device descriptor on another
firmware.

## Debug access to the Pro itself

The standalone MCU-Link read `0x410fd213` from `CPUID` at `0xe000ed00` through J3 under Verge,
under J-Link, and again after restoring Verge. The request used `verge read` with
`--chip LPC55S69JBD100 --protocol swd --speed 1000`. It accessed the Pro's Cortex-M33 through the
standalone MCU-Link. All J-Link requests in this run ended at the probe's USB interface.

## SEGGER's jumper-free update

After reinstalling `240702`, we used J-Link Commander V9.96 to open the Pro by serial with target
connection disabled. Commander offered and installed `J-Link MCU-Link V1 compiled Jun 9 2026
09:58:34`. We recorded usbmon event headers and Linux USB hotplug events for the Pro's port. A
control run saw `1fc9:0021` when we booted the `240702` image from ROM ISP.

| USB ID | What happened during SEGGER's update |
| --- | --- |
| `1366:1060` | Commander opened the July 2024 build. The device left USB. |
| `1366:1020` | The update interface appeared on the same port. Commander completed 118 bulk writes totalling 233,478 bytes to endpoint `0x01`. |
| `1366:1060` | The Pro returned with the June 2026 build. Commander reported that it had booted successfully. |

The [capture](update-usb.json) contains timings, endpoints, and byte counts. The monitor dropped
zero events. Only the two SEGGER IDs appeared during the update. J4 is the way we verified into
LPC55S69 ROM ISP from J-Link.

verge, from verge-probe 0.3.0, lists both builds by their USB ID. A usbmon run of `verge list` on
the June build saw zero transfers to the Pro.

On the host, `JLINKARM_GetEmbeddedFWString` in V9.96 returned the June build string when given
either the July or June build string. It returned `-1` and an empty result for an unrecognised
probe string. This lookup ran with USB unavailable to the calling process.

### Loader commands and transfer framing

We recorded a [control session](update-usb-control.json) with automatic updates disabled and an
[ordered trace](update-usb-ordered.json) while asking the V9.96 library to replace the June build
with its bundled copy. Both captures had zero dropped events. The ordered trace keeps selected
short messages, each transfer's length and status, and the USB hotplug events. It keeps checksums
of the upload blocks and omits their bytes.

| Stage | Observed sequence |
| --- | --- |
| Running probe, `1366:1060` | Bulk OUT `0x03` sent `06`. A one-byte bulk IN reply followed. The device detached and appeared as `1366:1020`. The control session stayed attached and sent no `06`. |
| Loader, `1366:1020` | Bulk OUT `0x01` sent `01`. Bulk IN `0x81` returned `70 00` followed by a 112-byte reply. |
| Start upload | Bulk OUT sent `06`. Bulk IN returned `00`. Bulk OUT then sent `00 d0` and `0e 00` in two writes. |
| Transfer image | Bulk OUT sent 114 writes of 2,048 bytes, totalling 233,472 bytes. All completed with status zero. Bulk IN then returned `00`. |
| Reboot | The loader detached. The Pro returned as `1366:1060`. A fresh session read back the June build string. |

The two 16-bit words, `0xd000` and `0x000e` read little-endian, fit the upload's byte count: the
low 14 bits of the first with the second above them make `0x39000`, exactly the byte count of the
114 data writes. One upload doesn't show how a smaller one is sized.

The replacement API returned `-1` on the original session after the device re-enumerated. A
separate open confirmed that the June build was running. The image format and the loader's
acceptance checks remain open.
