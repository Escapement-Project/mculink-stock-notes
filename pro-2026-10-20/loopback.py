# /// script
# requires-python = ">=3.11"
# dependencies = ["pyserial"]
# ///
"""Loop random bytes through every CDC port of one probe, each port's TX jumpered to its RX.

    uv run loopback.py N4PDLW9HYMBKE --baud 115200,1e6,3e6
    uv run loopback.py N4PDLW9HYMBKE --together

Ports are named by USB interface, from the location pyserial reports (`3-2.2:1.2` is interface 2),
so the two VCOMs of an MCU-Link Pro are told apart without relying on tty numbering. Each rate sends
one second's worth. --together runs every port at once, at the first rate.
"""
import argparse
import os
import threading
import time

import serial
from serial.tools import list_ports


def ports_of(serial_number: str) -> list[tuple[int, str]]:
    found = []
    for p in list_ports.comports():
        if p.serial_number == serial_number and p.location and ":" in p.location:
            interface = int(p.location.rsplit(".", 1)[1])
            found.append((interface, p.device))
    return sorted(found)


def loop(device: str, baud: int) -> tuple[int, int, bool]:
    size = baud // 10
    data = os.urandom(size)
    got = bytearray()
    with serial.Serial(device, baud, timeout=0.5) as s:
        s.reset_input_buffer()

        def reader() -> None:
            quiet_since = time.perf_counter()
            while len(got) < size and time.perf_counter() - quiet_since < 2.0:
                chunk = s.read(4096)
                if chunk:
                    got.extend(chunk)
                    quiet_since = time.perf_counter()

        thread = threading.Thread(target=reader)
        thread.start()
        s.write(data)
        thread.join()
    return len(got), size, bytes(got) == data


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("serial", help="the probe's USB serial number")
    ap.add_argument("--baud", type=lambda v: [int(float(x)) for x in v.split(",")], default=[115200, 1_000_000])
    ap.add_argument("--together", action="store_true", help="every port at once, at the first rate")
    args = ap.parse_args()
    ports = ports_of(args.serial)
    if not ports:
        raise SystemExit(f"no CDC port for {args.serial}")
    failed = 0
    if args.together:
        results: dict[int, tuple[int, int, bool]] = {}
        threads = [threading.Thread(target=lambda i=i, d=d: results.__setitem__(i, loop(d, args.baud[0])))
                   for i, d in ports]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        for interface, device in ports:
            got, size, same = results[interface]
            failed += not same
            print(f"interface {interface} {device} at {args.baud[0]} baud, all ports at once: "
                  f"{got} of {size} bytes back, {'identical' if same else 'DIFFERENT'}")
        return failed != 0
    for interface, device in ports:
        for baud in args.baud:
            got, size, same = loop(device, baud)
            failed += not same
            print(f"interface {interface} {device} at {baud} baud: {got} of {size} bytes back, "
                  f"{'identical' if same else 'DIFFERENT'}")
    return failed != 0


if __name__ == "__main__":
    raise SystemExit(main())
