#!/bin/sh
# SP1 run 9, inside the container, on 485922d: what the simulator looks at, the seam's way and the mended way, and
# whether a file planted at each place the seam's way looked (in the tree) is read (opens.py; run 8's copy failed on
# a format string of its own).
mkdir -p build/sp1
echo "== start $(date)"
echo "== PATH $PATH"
python3 -I -B -X pycache_prefix=/tmp/pc9 sp1probe/opens.py build/sp1/r9-opens.txt > build/sp1/r9-opens-console.txt 2>&1
echo "opens.py exit $?"
cat build/sp1/r9-opens.txt
tail -4 build/sp1/r9-opens-console.txt
ls -d libs.ref build/libs.ref 2>&1
echo "== end $(date)"
