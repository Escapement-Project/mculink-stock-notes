# /// script
# requires-python = ">=3.11"
# dependencies = ["pyusb"]
# ///
"""Send every vendor command id, bare, and record each reply.

    uv run vendor_ids.py N4PDLW9HYMBKE > vendor-ids.txt

CMSIS-DAP leaves 0x80 to 0x9F to the probe. Each id goes out alone, without a payload, over the
CMSIS-DAP v2 bulk interface, except 0x81 0x01, which restarts stock into its bootloader and is not
sent. After each one, DAP_Info's firmware version shows the next reply is still the next command's.
"""
import os
import sys
import time
from pathlib import Path

# mculink-verge's tools/dap.py, from a checkout beside this repository or the one MCULINK_VERGE names.
firmware = Path(os.environ.get("MCULINK_VERGE", Path(__file__).resolve().parents[2] / "mculink-verge"))
sys.path.insert(0, str(firmware / "tools"))
from dap import find  # noqa: E402

serial = sys.argv[1]
probe = find(serial)[0]
print(f"# {serial}: {probe.product!r}")


def send(request: bytes) -> str:
    start = time.monotonic()
    try:
        reply = probe.command(request, timeout=1000).hex(" ")
    except Exception as error:  # noqa: BLE001 - record whatever the probe does
        reply = f"{type(error).__name__} {error}"
    return f"{reply}  ({(time.monotonic() - start) * 1000:.1f} ms)"


for sub in (0x02, 0x04, 0x09):
    print(f"info {sub:#04x}: {send(bytes([0x00, sub]))}")
for vendor in range(0x80, 0xA0):
    print(f"{vendor:02x}: {send(bytes([vendor]))}")
    print(f"   then info 0x09: {send(bytes([0x00, 0x09]))}")
