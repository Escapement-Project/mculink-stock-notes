# How NXP's firmware answers for an unsupported endpoint (2026-10-20)

Observed over USB: `endpoint_status.py <serial> <endpoint>` sends GET_STATUS and
CLEAR_FEATURE(ENDPOINT_HALT) through the endpoint's interface. Output is in
`stock-endpoint-status.txt`.

The MCU-Link Pro `N4PDLW9HYMBKE` on NXP's firmware V3.172, no jumpers, answers GET_STATUS for 0x86,
a notification endpoint beyond the controller's EP5, with `00 00` (not halted). It acknowledges
CLEAR_FEATURE(ENDPOINT_HALT), as it does for endpoint 0x83. It does not return a Request Error.

The traceback at the end of the output is the script failing to reattach a kernel driver: detaching
cdc-acm from the data interface had also unbound the control interface. The script was then changed
to reattach every interface it found bound.
