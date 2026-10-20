# The MCU-Link Pro on stock V3.172, observed over USB (2026-10-20)

Unit `N4PDLW9HYMBKE`, product string `MCU-LINK Pro (r1CF) CMSIS-DAP V3.172`, `bcdDevice` 3.37, at
high speed. No jumpers fitted. Observed behaviour only: descriptors with `lsusb -v` and traffic with
usbmon.

## The configuration (`lsusb-v.txt`)

Seven interfaces, `wTotalLength` 228, bus-powered 0x80. No CMSIS-DAP v1 HID interface.

| interface | what | endpoints |
| --- | --- | --- |
| 0 | vendor, string = the product string (CMSIS-DAP v2) | EP1 OUT, EP1 IN, bulk 512 |
| 1 | HID "MCU-LINK NXP TRACE/POWER" | EP2 IN interrupt 1024 bytes, interval 2; EP2 OUT interrupt 10 bytes, interval 3 |
| 2, 3 | CDC "VCOM", with an IAD | notification EP6 IN interrupt 16 bytes, interval 16; data EP3 OUT and IN, bulk 512 |
| 4, 5 | CDC "VCOM2", with an IAD | notification EP7 IN interrupt 16 bytes, interval 16; data EP4 OUT and IN, bulk 512 |
| 6 | HID "LPCSIO" | EP5 IN and EP5 OUT, interrupt 64 bytes, interval 4 |

Every endpoint the controller has (EP1 to EP5, each direction) carries data. The two notification
endpoints are EP6 IN and EP7 IN, numbers USB1 does not have: UM11126 §43.2 gives six logical
endpoints counting control, and NXP's register header masks `EPSKIP` to 12 physical
(`USBHSD_EPSKIP_SKIP_MASK` 0xFFF). Their interval, 16 at high speed, is one poll every 2^15
microframes, 4.1 s.

## The notification endpoints in use (`usbmon-vcom-open.txt`, `usbmon-vcom-13s.txt`)

Opening `ttyACM0` (VCOM) and holding it 13 s: cdc_acm submits one interrupt IN on EP6, which stays
pending, no data and no error, until the close kills it (-2). The same for `ttyACM1` on EP7 over 2 s.
A missing handshake would have completed it with a protocol error after the host's retries, so on
this host (xHCI, Linux 7.2) the phantom endpoints look like ones with nothing to send. usbmon does
not show tokens, so whether the controller NAKs EP6 or something else happens on the wire is not
seen.

## Loopbacks on stock (`loopback.py`, `loopback-stock.txt`, `usbmon-loopback.txt.xz`)

J19 pin 8 jumpered to pin 9 (VCOM, through U14 and U15, VDD_IO_REF open so 3.3 V), and J26 pin 4
to pin 5 (VCOM2, unbuffered). One second of random bytes per rate:

| port | 115200 | 1 Mbaud | 3 Mbaud | both at 3 Mbaud |
| --- | --- | --- | --- | --- |
| VCOM, `ttyACM0`, interface 2 | identical | identical | identical | identical |
| VCOM2, `ttyACM1`, interface 4 | identical | identical | identical | identical |

The very first run, taken as the wiring was finished, returned nothing on VCOM and 17 bytes too
many on VCOM2 at 115200; every run after it was clean. Throughout, each open submitted one
notification read on EP6 or EP7, and each completed only at the close (-2): never data, never an
error, with both ports carrying data.
