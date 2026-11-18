# What NXP's firmware puts on the wire

NXP's firmware V3.172 on the standalone MCU-Link, driving an MSPM0L1306 over SWD. Observed with a
logic analyser on SWDIO and SWCLK at the target's pins, while a host sent the same commands at each
clock asked for (2026-10-20). The measurements themselves, and the tools that took them, are in
mculink-bench.

- **The clock on the wire is well under the clock asked for, and stops rising at 25 MHz asked.**
  It climbs in three steps: up to 8 MHz asked, 10 to 14, and 16 to 20. At 10 MHz asked the data
  bits run at about 6.4 MHz. From 25 MHz asked to 50 the wire is identical, period for period: data
  bits at about 9.6 MHz for reads and 10.7 for writes.
- **The acknowledge is clocked faster than the rest, and faster than asked.** At 10 MHz asked it
  runs at about 11.6 MHz, at 16 asked about 18.8. From 25 MHz asked, the request phase has the
  fastest period anywhere in a transfer, about 19 MHz, with the acknowledge close behind.
- **From 25 MHz asked, NXP's firmware sometimes misreads an acknowledge, and the fault is the
  probe's.** It happens when a second command is already queued behind the one on the wire. On the
  wire, every misread transfer carries OK from the target and the right data. Each one follows a
  pause of about 3 µs on the clock that launches the first acknowledge bit. After it, the clock that
  reads the second bit comes short. The probe reports 3, which is OK read one bit late, and the
  clocks that follow are its recovery from a protocol error, not data. Pauses at other positions
  read correctly, and none misread at 20 MHz asked or below.
- **Pipelined commands fail at 50 MHz asked.** With two or more commands queued, runs stop
  partway with an invalid acknowledge. With one command at a time, they do not. Hosts that queue
  commands, probe-rs among them, fail there too.

## V3.174 on the MCU-Link Pro (2026-11-04)

NXP's firmware V3.174 on the MCU-Link Pro, recorded at 1 GS/s by an MSO's digital leads at the
target's pins: over SWD to an MSPM0L1306 LaunchPad, and over JTAG to a CC1312R1 LaunchPad. The
recordings are in mculink-recordings' `2026-11-04/` (`stock-swd-reads`, `stock-jtag-probe-rs`,
`stock-reads`).

- **SWD writes are V3.172's, to the cycle:** from 25 MHz asked, data bits at 10.7 MHz.
- **SWD reads run faster than V3.172's:** from 25 MHz asked, the read data at 10.0 MHz, one shorter
  period before parity aside, against 9.6; at 10 MHz asked, 6.8 against 6.4. The firmware, the board
  and the analyser all changed between the two recordings, so which one moved the reads is not
  settled.
- **JTAG's TCK is uneven.** At 1 MHz asked it runs at 0.95 MHz. At 10 MHz asked, in a 256 KiB read,
  its rising edges come a median 186 ns apart (5.4 MHz), with the 5th to 95th percentiles at 140 and
  233 ns. At 20 MHz asked and above, the attach's bursts run at a median 80 ns and end in a FAULT,
  and probe-rs does not attach from 12.5 MHz asked.

