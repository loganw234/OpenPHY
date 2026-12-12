#!/bin/sh
# SP1 run 4, inside the container, on the final commit 893d096: C, the breaks (E), smoke, F. Files under build/sp1/.
mkdir -p build/sp1
echo "== start $(date)"
echo "== PATH $PATH"
D=/headless/.local/bin:/foss/tools/bin:/foss/tools/sak:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/foss/tools/kactus2:/foss/tools/klayout:/foss/tools/osic-multitool
cp /headless/.spiceinit /tmp/sp1-home-spiceinit
{
echo "== C1 under env/run's PATH $(date)"
python3 -I -B -X pycache_prefix=/tmp/pc4 sp1probe/gate_standin.py pinned
echo "== clean up what the stand-in planted"
rm -rf /headless/.local/bin ngspice build/ngspice /tmp/sp1marks /tmp/sp1lib
cp /tmp/sp1-home-spiceinit /headless/.spiceinit
ls -la /headless/.local
echo "== C2 under the image's own PATH (not env/run's) $(date)"
env PATH="$D" python3 -I -B -X pycache_prefix=/tmp/pc4 sp1probe/gate_standin.py default
rm -rf /headless/.local/bin ngspice build/ngspice /tmp/sp1marks /tmp/sp1lib
cp /tmp/sp1-home-spiceinit /headless/.spiceinit
echo "== C end $(date)"
} > build/sp1/r4-c.txt 2>&1
cat build/sp1/r4-c.txt
echo "== E breaks $(date)"
python3 -I -B -X pycache_prefix=/tmp/pc4 sp1probe/breaks.py build/sp1/r4-breaks.txt > build/sp1/r4-breaks-console.txt 2>&1
cat build/sp1/r4-breaks.txt
echo "== smoke: sim/smoke.py with the mended sim/spice.py, then in a copy with the seam's (11cd438) $(date)"
python3 -I -B -X pycache_prefix=/tmp/pc4 sim/smoke.py > build/sp1/r4-smoke-mended.txt 2>&1; echo "mended exit $?"
rm -rf /tmp/sp1old; mkdir -p /tmp/sp1old
tar --exclude=./build --exclude=./sp1probe -cf - . | (cd /tmp/sp1old && tar xf -)
cp sp1probe/spice_old.py /tmp/sp1old/sim/spice.py
(cd /tmp/sp1old && python3 -I -B -X pycache_prefix=/tmp/pc4o sim/smoke.py) > build/sp1/r4-smoke-old.txt 2>&1; echo "old exit $?"
if diff build/sp1/r4-smoke-old.txt build/sp1/r4-smoke-mended.txt > build/sp1/r4-smoke-diff.txt; then echo "smoke: the two outputs are identical"; else echo "smoke: they differ:"; cat build/sp1/r4-smoke-diff.txt; fi
wc -l build/sp1/r4-smoke-mended.txt build/sp1/r4-smoke-old.txt
tail -2 build/sp1/r4-smoke-mended.txt
echo "== F $(date)"
python3 -I -B -X pycache_prefix=/tmp/pc4 sp1probe/f_check.py build/sp1/r4-f.txt > build/sp1/r4-f-console.txt 2>&1
cat build/sp1/r4-f.txt
echo "== end $(date)"
