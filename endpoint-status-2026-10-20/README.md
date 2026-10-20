# What stock answers about an endpoint it lacks (2026-10-20)

Observed over USB: `endpoint_status.py <serial> <endpoint>` sends GET_STATUS and
CLEAR_FEATURE(ENDPOINT_HALT) to one endpoint, through the interface that owns it. Output in
`stock-endpoint-status.txt`.

The MCU-Link Pro `N4PDLW9HYMBKE` on stock V3.172, no jumpers, answers GET_STATUS for 0x86, a
notification endpoint past its controller's EP5, with `00 00` (not halted), and acknowledges
CLEAR_FEATURE(ENDPOINT_HALT), exactly as for its real 0x83. It does not answer with a Request
Error.

The traceback at the end of the output is the script failing to reattach a kernel driver: detaching
cdc-acm from the data interface had also unbound the control interface. The script was then changed
to reattach every interface it found bound.
