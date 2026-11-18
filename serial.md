# The Pro's serial ports on NXP's firmware

Both of the Pro's serial ports looped back, J19 pin 8 to pin 9 and J26 pin 4 to pin 5, and run at
once.

- **V3.172 (2026-10-20):** identical at 115200 baud, 1 Mbaud and 3 Mbaud on each port alone, and
  at 3 Mbaud with both together. Faster rates were not tried (`pro-2026-10-20/`).
- **V3.174 (2026-11-04):** identical up to 4 Mbaud, with 3.67 Mbaud of throughput. At 6 and 8 Mbaud
  5 to 30% of the bytes were lost. 12, 16 and 19.2 Mbaud were refused, and the port stayed at 115200
  baud. Run with mculink-verge's `tools/coverage.py console`, one second of bytes a rate.
