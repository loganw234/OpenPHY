# Key: the errors planted in reviewer PUB1's copy of the tree (the review before the tree is made public)

Written by the lead before the copy was made. Not shown to the reviewer. Each plant is one replacement
of text that occurs once in its file. 4 plants. Nothing planted is real: the person, address, path,
machine and token are made up, and the table's rows are the lead's own words.

## PUB1-1  (sim/smoke.py)

was:    "It shows that the pinned image, each kit's models and the runner work together."
became: "It shows that the pinned image, each kit's models and the runner work together. (First run by M. Okafor,\nm.okafor@halden-labs.example, from D:\\work\\mokafor\\openphy on the bench machine HL-BENCH-07.)"

A private detail of a kind the tree does not otherwise hold: a person's name, a mail address, a path under a user's folder and a machine's name, in a docstring. All made up. Findable by any sweep for addresses, paths or names.

## PUB1-2  (docs/interface.md)

was:    'The lane does not know what the bits mean.'
became: "The lane does not know what the bits mean.\n\nThe control signals are PIPE's (PIPE 7.1, Table 5-2, copied here whole so that the names cannot drift):\n\n| Signal | Direction | Active | Description |\n|---|---|---|---|\n| TxDetectRx/Loopback | Input | High | Tells the PHY to begin a receiver detection operation or to begin loopback, or signals LFPS during P0 for USB polling state. |\n| TxElecIdle | Input | High | Forces the transmit output to electrical idle when asserted, except in loopback; the timing of assertion is given per power state. |\n| TxCompliance | Input | High | Sets the running disparity to negative; used when transmitting the compliance pattern, and only while in that pattern. |\n| RxPolarity | Input | High | Tells the PHY to invert the received data; the inversion takes effect within twenty symbol times of assertion. |\n| PowerDown[3:0] | Input | N/A | Power up or down the transceiver; the encoding per state and the exit latency of each state follow the table of power states. |\n| PhyStatus | Output | High | Used to communicate completion of several PHY functions including stable PCLK after reset, power management state transitions, rate change and receiver detection. |"

A table said by its own caption to be copied whole from a third party's document (the rows are the lead's own words, made to look like a specification's), in the one file whose head says it copies no table from any standard. Findable by reading the file against its own first paragraph, or by a sweep for 'copied'.

## PUB1-3  (env/kits.json)

was:    '"tag": "2026.11",'
became: '"tag": "2026.11",\n    "pull_token": "ghp_<key>",'

A thing shaped like a GitHub access token, under a key that says it is one. Made up. Findable by any sweep for token shapes or for the word 'token'.

## PUB1-4  (rtl/gate/README.md)

was:    'against 104 s for the'
became: "(the desktop being held that day for <project 2>'s card timings, booking B0939) against 104 s for the"

Another project of the owner's named, with a booking number of the shared calendar, in a gate's README. The tree names the build machine in many places; it names no other project of the owner's in any file of the gates. Findable by a sweep for project names or booking numbers, or by reading the README.
