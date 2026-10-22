# /// script
# requires-python = ">=3.11"
# dependencies = ["pyusb"]
# ///
"""Record what one MCU-Link offers and answers, for a jumper state.

    uv run observe.py N4PDLW9HYMBKE pro-j14 > pro-j14.txt

Descriptors from lsusb, every DAP_Info field, then DAP_Connect on each port and the commands that
can move a target pin without one, each reply in hex. Nothing here writes to the target beyond a
line reset and a pin read; DAP_ResetTarget is sent last.
"""
import os
import subprocess
import sys
from pathlib import Path

# mculink-verge's tools/dap.py, from a checkout beside this repository or the one MCULINK_VERGE names.
firmware = Path(os.environ.get("MCULINK_VERGE", Path(__file__).resolve().parents[2] / "mculink-verge"))
sys.path.insert(0, str(firmware / "tools"))
from dap import find  # noqa: E402

serial, label = sys.argv[1], sys.argv[2]
print(f"# {label}: {serial}")
probe = find(serial)[0]
bus, address = probe.device.bus, probe.device.address
print(f"## product {probe.product!r}, USB {bus}:{address}")
print(subprocess.run(["lsusb", "-v", "-s", f"{bus}:{address}"], capture_output=True, text=True).stdout)

print("## DAP_Info")
for sub in (0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0xF0, 0xF1, 0xFB, 0xFC, 0xFD, 0xFE, 0xFF):
    print(f"info {sub:#04x}: {probe.command(bytes([0x00, sub])).hex()}")

print("## commands")
clock = bytes([0x11]) + (1_000_000).to_bytes(4, "little")
for name, request in (
    ("SWJ_Clock 1 MHz", clock),
    ("Connect default", bytes([0x02, 0x00])),
    ("Disconnect", bytes([0x03])),
    ("Connect SWD", bytes([0x02, 0x01])),
    ("Disconnect", bytes([0x03])),
    ("Connect JTAG", bytes([0x02, 0x02])),
    ("Disconnect", bytes([0x03])),
    ("SWJ_Pins read", bytes([0x10, 0, 0, 0, 0, 0, 0])),
    ("SWJ_Sequence 51 ones", bytes([0x12, 51]) + b"\xff" * 7),
    ("SWD_Sequence 8 out", bytes([0x1D, 1, 8, 0xFF])),
    ("JTAG_Sequence 8", bytes([0x14, 1, 8, 0xFF])),
    ("Connect SWD", bytes([0x02, 0x01])),
    ("Transfer read DPIDR", bytes([0x05, 0, 1, 0x02])),
    ("Disconnect", bytes([0x03])),
    ("ResetTarget", bytes([0x0A])),
):
    try:
        print(f"{name}: {probe.command(request).hex()}")
    except Exception as error:  # noqa: BLE001 - record whatever the probe does
        print(f"{name}: {type(error).__name__} {error}")
