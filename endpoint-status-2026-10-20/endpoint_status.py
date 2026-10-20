# /// script
# requires-python = ">=3.11"
# dependencies = ["pyusb"]
# ///
"""What a device answers to GET_STATUS and CLEAR_FEATURE(ENDPOINT_HALT) for one endpoint.

    uv run endpoint_status.py N4PDLW9HYMBKE 0x86

Linux lets a program address an endpoint request only through the interface that owns the
endpoint, so that interface's kernel driver is detached for the two requests and reattached after.
"""
import sys

import usb.core
import usb.util

serial, endpoint = sys.argv[1], int(sys.argv[2], 0)
device = next(d for d in usb.core.find(find_all=True, idVendor=0x1FC9, idProduct=0x0143)
              if usb.util.get_string(d, d.iSerialNumber) == serial)
configuration = device.get_active_configuration()
owner = next(i.bInterfaceNumber for i in configuration for e in i if e.bEndpointAddress == endpoint)
bound = [i.bInterfaceNumber for i in configuration if device.is_kernel_driver_active(i.bInterfaceNumber)]
detached = device.is_kernel_driver_active(owner)
if detached:
    device.detach_kernel_driver(owner)
try:
    usb.util.claim_interface(device, owner)
    for name, call in (
        ("GET_STATUS", lambda: device.ctrl_transfer(0x82, 0x00, 0, endpoint, 2, timeout=1000)),
        ("CLEAR_FEATURE(ENDPOINT_HALT)", lambda: device.ctrl_transfer(0x02, 0x01, 0, endpoint, None, timeout=1000)),
    ):
        try:
            print(f"{serial} interface {owner} endpoint {endpoint:#04x} {name}: {call()!r}")
        except usb.core.USBError as error:
            print(f"{serial} interface {owner} endpoint {endpoint:#04x} {name}: {error}")
finally:
    usb.util.release_interface(device, owner)
    # cdc-acm lets go of a function's two interfaces together and binds through the control one,
    # so put back every interface that had a driver, the control interfaces first.
    for number in sorted(bound, key=lambda n: configuration[(n, 0)].bInterfaceClass != 0x02):
        if not device.is_kernel_driver_active(number):
            try:
                device.attach_kernel_driver(number)
            except usb.core.USBError:
                pass
