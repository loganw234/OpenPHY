# The lane's interface

This is OpenPHY's own description of what a lane offers the logic above it. It is written in OpenPHY's words
and copies no table from any standard (PLAN D3). The owning file is `spec/interface.json`: the word widths and
the list of services are stated there, and `gates/run` fails if this document and that file disagree on
either. Where a figure is quoted here, its source and standing are in that file.

## The data path

A lane carries a raw parallel word with its clock, in each direction: transmit and receive. The word is 10, 20
or 40 bits wide. The lane does not know what the bits mean.

Bit 0 of a word is the first bit on the line and the highest bit is the last, in both directions. A received
word holds its bits in the order they arrived, the earliest in bit 0. Which bit of the stream lands in bit 0
of a received word is not fixed by the lane: finding where a code word starts is the adapter's. An adapter
that sends 10-bit code words puts the first-sent bit of a code word in the lowest bit, and in a 20- or 40-bit
word the first code word in the lowest ten bits.

Everything that gives the bits meaning belongs to an adapter, one per protocol: encoding, the elastic buffer,
loopback, scrambling and link training. This is the division that the PHY Interface for PCI Express calls its
SerDes architecture (PLAN D1).

## The services

The protocols need some analog work that only the lane can do. Each is a service with an identifier, which is
the name `spec/interface.json` uses.

| Service | What the lane does |
|---|---|
| `receiver_detect` | Tells the adapter whether a far-end receiver is attached, by stepping the transmit common mode and timing the response. It lines up with PIPE's `TxDetectRx`. |
| `signal_detect` | Reports whether the receive pair carries a signal, against a window the adapter sets. The windows differ by protocol, so the window is a setting and not a constant. |
| `transmit_idle` | Puts the transmit pair into electrical idle and brings it back, fast enough for out-of-band bursts. |
| `transmit_level` | Sets transmit swing and de-emphasis at run time. It lines up with PIPE's transmit coefficient word. |
| `termination_calibration` | Sets the output and input impedance by calibration against a reference. |

## Timing

No service has a timing figure yet. Each `timing` entry in `spec/interface.json` is `null` until the cell that
gives the service has been designed, and anything that stands in for the lane (PLAN D20) is held to the
figures once they are set. Setting one is a change to `spec/interface.json` and goes past a verifier.
