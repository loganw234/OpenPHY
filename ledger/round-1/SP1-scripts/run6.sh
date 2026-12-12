#!/bin/sh
# SP1 run 6, inside the container: what the simulator opens and starts, as sim/spice.py starts it.
mkdir -p build/sp1
echo "== start $(date)"
echo "== PATH $PATH"
python3 -I -B -X pycache_prefix=/tmp/pc6 sp1probe/opens.py build/sp1/r6-opens.txt > build/sp1/r6-console.txt 2>&1
echo "opens.py exit $?"
cat build/sp1/r6-opens.txt
tail -5 build/sp1/r6-console.txt
echo "== end $(date)"
