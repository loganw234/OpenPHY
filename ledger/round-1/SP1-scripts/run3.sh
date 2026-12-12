#!/bin/sh
# SP1 run 3, inside the container: C (the stand-in, under env/run's PATH and under the image's own), the breaks (E),
# and F. Each part writes a file under build/sp1/.
mkdir -p build/sp1
echo "== start $(date)"
echo "== PATH $PATH"
D=/headless/.local/bin:/foss/tools/bin:/foss/tools/sak:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/foss/tools/kactus2:/foss/tools/klayout:/foss/tools/osic-multitool
cp /headless/.spiceinit /tmp/sp1-home-spiceinit
{
echo "== C1 under env/run's PATH $(date)"
python3 -I -B -X pycache_prefix=/tmp/pc3 sp1probe/gate_standin.py pinned
echo "== clean up what the stand-in planted"
rm -rf /headless/.local/bin ngspice build/ngspice /tmp/sp1marks /tmp/sp1lib
cp /tmp/sp1-home-spiceinit /headless/.spiceinit
ls -la /headless/.local
echo "== C2 under the image's own PATH (not env/run's) $(date)"
env PATH="$D" python3 -I -B -X pycache_prefix=/tmp/pc3 sp1probe/gate_standin.py default
rm -rf /headless/.local/bin ngspice build/ngspice /tmp/sp1marks /tmp/sp1lib
cp /tmp/sp1-home-spiceinit /headless/.spiceinit
echo "== C end $(date)"
} > build/sp1/c.txt 2>&1
tail -3 build/sp1/c.txt
echo "== E breaks $(date)"
python3 -I -B -X pycache_prefix=/tmp/pc3 sp1probe/breaks.py build/sp1/breaks.txt > build/sp1/breaks-console.txt 2>&1
tail -2 build/sp1/breaks.txt
echo "== F $(date)"
python3 -I -B -X pycache_prefix=/tmp/pc3 sp1probe/f_check.py build/sp1/f.txt > build/sp1/f-console.txt 2>&1
grep -E "^(TEST|GATES|CONTROL)" build/sp1/f.txt
echo "== end $(date)"
