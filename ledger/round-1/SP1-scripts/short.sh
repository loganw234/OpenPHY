#!/bin/sh
# SP1 run 2: the PATH the container was given, and the environment check's lines.
mkdir -p build/sp1
{
echo "== date"; date
echo "== id"; id
echo "== PATH"; echo "$PATH"
echo "== PID 1 command line"; tr '\0' ' ' < /proc/1/cmdline; echo
echo "== env/inside.py check"
python3 -I -B -X pycache_prefix=/tmp/pc2 env/inside.py check; echo "exit $?"
echo "== sim.spice at load"
python3 -I -B -X pycache_prefix=/tmp/pc2 -c 'import sys; sys.path.insert(0, "."); from sim import spice; print(spice.SIMULATOR); print(sorted(spice.INITS)); print(spice.simulator(dict(__import__("os").environ))[0])'
echo "== end"; date
} > build/sp1/short.txt 2>&1
cat build/sp1/short.txt
