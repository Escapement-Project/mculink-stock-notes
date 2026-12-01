# /// script
# requires-python = ">=3.10"
# dependencies = ["pyusb"]
# ///
"""Read J-Link identity and time its USB capability query without a target."""
import argparse
import statistics
import time

import usb.core
import usb.util


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bus", type=int)
    parser.add_argument("address", type=int)
    parser.add_argument("--usb-only", action="store_true")
    args = parser.parse_args()

    device = usb.core.find(bus=args.bus, address=args.address)
    if device is None:
        raise SystemExit("Nothing at the specified USB address")

    def device_descriptor():
        return bytes(device.ctrl_transfer(0x80, 6, 0x0100, 0, 18, timeout=500))

    descriptor = device_descriptor()
    if len(descriptor) != 18 or descriptor[:2] != b"\x12\x01":
        raise ValueError("expected an 18-byte USB device descriptor")
    print(f"USB device: {device.idVendor:04x}:{device.idProduct:04x}")
    measure("USB GET_DESCRIPTOR", device_descriptor, descriptor)
    if args.usb_only:
        usb.util.dispose_resources(device)
        return
    if device.idVendor != 0x1366:
        raise SystemExit("The specified USB address does not hold a SEGGER device")
    [interface] = [
        interface for interface in device.get_active_configuration()
        if (interface.bInterfaceClass, interface.bInterfaceSubClass,
            interface.bInterfaceProtocol) == (255, 255, 255)
        and interface.bNumEndpoints == 2
        and all(usb.util.endpoint_type(ep.bmAttributes) == usb.util.ENDPOINT_TYPE_BULK
                for ep in interface)
    ]
    [incoming] = [ep for ep in interface if ep.bEndpointAddress & 0x80]
    [outgoing] = [ep for ep in interface if not ep.bEndpointAddress & 0x80]

    def read(size):
        data = bytes(incoming.read(size, timeout=500))
        if len(data) != size:
            raise ValueError(f"expected {size} reply bytes, received {len(data)}")
        return data

    def send(command):
        if outgoing.write(command, timeout=500) != len(command):
            raise ValueError("short command write")

    def query(command, size):
        send(command)
        return read(size)

    usb.util.claim_interface(device, interface.bInterfaceNumber)
    try:
        # Command formats follow probe-rs's J-Link driver at fc3d3095.
        caps = int.from_bytes(query(b"\xe8", 4), "little")
        send(b"\x01")
        version_size = int.from_bytes(read(2), "little")
        if not 0 < version_size < 256:
            raise ValueError(f"unrecognised firmware string length: {version_size}")
        version = read(version_size).split(b"\0", 1)[0].decode("ascii", errors="replace")
        print("Firmware:", version)
        print(f"Legacy capabilities: 0x{caps:08x}")
        if caps & (1 << 1):
            hw = int.from_bytes(query(b"\xf0", 4), "little")
            print(f"Hardware version: {hw}")
        if caps & (1 << 17):
            interfaces = int.from_bytes(query(b"\xc7\xff", 4), "little")
            print(f"Advertised target interface mask: 0x{interfaces:08x}")
        millivolts = int.from_bytes(query(b"\x07", 8)[:2], "little")
        print(f"Reported VTref: {millivolts} mV")

        measure("GetCaps", lambda: query(b"\xe8", 4), caps.to_bytes(4, "little"))
    finally:
        usb.util.dispose_resources(device)


def measure(label, request, expected):
    samples_us = []
    for _ in range(210):
        start_ns = time.perf_counter_ns()
        reply = request()
        samples_us.append((time.perf_counter_ns() - start_ns) / 1000)
        if reply != expected:
            raise ValueError(f"{label} reply changed during the run")
    samples_us = sorted(samples_us[10:])
    print(f"{label} x200, us: median {statistics.median(samples_us):.1f}, "
          f"p95 {samples_us[189]:.1f}, min {samples_us[0]:.1f}, max {samples_us[-1]:.1f}")


if __name__ == "__main__":
    main()
