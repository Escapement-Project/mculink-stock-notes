# What stock puts on the SWD wire

Stock V3.172 on the plain MCU-Link, driving an MSPM0L1306 over SWD. Observed with a logic analyser
on SWDIO and SWCLK at the target's pins, while a host sent the same commands at each requested
clock (2026-10-20). The measurements themselves, and the tools that took them, are in
mculink-bench.

- **The clock on the wire is well under the clock asked for, and stops rising at 25 MHz asked.**
  It climbs in three steps: up to 8 MHz asked, 10 to 14, and 16 to 20. At 10 MHz asked the data
  bits run at about 6.4 MHz. From 25 MHz asked to 50 the wire is identical, period for period: data
  bits at about 9.6 MHz for reads and 10.8 for writes.
- **The acknowledge is clocked faster than the rest, and faster than asked.** At 10 MHz asked it
  runs at about 11.6 MHz, at 16 asked about 18.8. From 25 MHz asked, the request phase has the
  fastest period anywhere in a transfer, about 19 MHz, with the acknowledge close behind.
- **From 25 MHz asked, stock sometimes misreads an acknowledge, and the fault is the probe's.**
  It happens when a second command is already queued behind the one on the wire. On the wire, every
  misread transfer carries OK from the target and the right data. Each one follows a pause of
  about 3 µs on the clock that launches the first acknowledge bit. After it, the clock that reads
  the second bit comes short. The probe reports 3, which is OK read one bit late, and the clocks
  that follow are its recovery from a protocol error, not data. Pauses at other positions read
  correctly, and none misread at 20 MHz asked or below.
- **Pipelined commands fail at 50 MHz asked.** With two or more commands queued, runs stop
  partway with an invalid acknowledge. With one command at a time, they do not. Hosts that queue
  commands, probe-rs among them, fail there too.
