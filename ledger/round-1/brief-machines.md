# Where simulator runs go: two machines (added 2026-12-09, after the owner's word)

The owner, 2026-12-09, verbatim and whole: "*If the tooling setup would benefit from a high ram machine, you
can ssh into the aibox machine to get things setup there as well. Aiming to have fairly high parallel work on
this project so plan to take advantage of fanning work out when we can."

What follows is the lead's arrangement under that, not his words.

- **Two machines can run the pinned image.** The desktop (where you are; 46 GiB to Docker, shared with
  Logan's own work and with other projects' timed runs) and **aibox** (a Xeon W-2135, 12 threads, 128 GiB,
  about 62 GiB to Docker; reached by ssh with a key, no password).
- **How.** The same command, with one variable in front:

      OPENPHY_ENV_HOST=aibox python -I env/run -- CMD ARG ...

  Your worktree is copied to aibox as it stands (not `.git`, not `.ledger`), the command runs there in the
  pinned image with the network off, its output and exit code come back, and every file it wrote or changed
  comes back into your worktree. Nothing is left on aibox. A file the command *deleted* does not come back
  as a deletion. The round trip costs about 15 seconds on top of the run, so put many simulator runs in one
  command (a script that runs them, in parallel where it can) and not one run per call. Exit code 4 means
  aibox could not be used and nothing ran: that is no result; fall back to the desktop or try again, and
  say so in your ledger. Exit code 3 means the image is not there yet.
- **Is it ready?** `OPENPHY_ENV_HOST=aibox python -I env/run --check` ends with `ENVIRONMENT: as pinned`
  when it is. The image was still being fetched there when this was written. Until it is ready, write and
  read; keep desktop runs short.
- **Prefer aibox for anything over a minute or two**, and for anything run in parallel. Use at most **three
  simulator processes at once** there per agent (four circuit agents share 12 threads).
- **The desktop is not to be loaded on 2026-12-10 between 08:30 and 11:30, nor between 14:30 and 16:30**:
  another project's timing runs hold it (booked sensitive). No Docker run of yours on the desktop then, of
  any length.
- **Booking.** A run of ten minutes or more on aibox is booked like any other:
  `timesheet.py book aibox --mode shared --from now --until "..." --who OpenPHY/<you> --why "..."`, released
  when done. The lead holds a notice on aibox (B0950) for the setup; that does not cover your long runs.
- **What you may not do on aibox.** Nothing but `env/run` with the variable. No ssh of your own, no pulls, no
  installs, no change to its Docker (other images and two running containers there belong to the owner's
  other work), no GPU. If `env/run` there misbehaves, write what you saw in your ledger and tell the lead in
  your report; do not repair it on the machine.
- **A verdict is the desktop's or aibox's alike** as long as the run's first lines show the environment
  check passed where it ran: the image is the same digest, and the check compares the kit files with their
  manifests on that machine. Say in each kept run which machine made it.
