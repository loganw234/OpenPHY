#!/bin/sh
# SP1 run 7, inside the container, on the final commit (sim/spice.py now starts the simulator in its own directory):
# what the simulator looks at (opens.py), test_env/test_sim twice and the other tests that reach sim.spice, the
# breaks, the stand-in parcel under both PATHs, smoke against the seam's spice.py, gate A's fail_clamp control and
# gates/run --no-tests, each on a tree from git archive of HEAD. Files under build/sp1/.
mkdir -p build/sp1
echo "== start $(date)"
echo "== PATH $PATH"
rm -rf /tmp/sp1r7; mkdir -p /tmp/sp1r7/final
tar xf sp1probe/final7.tar -C /tmp/sp1r7/final
echo "== opens $(date)"
python3 -I -B -X pycache_prefix=/tmp/pc7 sp1probe/opens.py build/sp1/r7-opens.txt > build/sp1/r7-opens-console.txt 2>&1
echo "opens.py exit $?"
grep -v "^    " build/sp1/r7-opens.txt
grep "^    " build/sp1/r7-opens.txt | grep -v "/tmp/tmp\|/proc/self\|\.ngspice_history\|\.terminfo\|  \[found; elsewhere; writer /tmp\]"
echo "== tests $(date)"
for r in 1 2; do
  for t in test_env.py test_sim.py; do
    s=$(date +%s)
    (cd /tmp/sp1r7/final && python3 -I -B -m unittest discover -s tests -t . -p $t) > build/sp1/r7-$r-$t.txt 2>&1
    echo "TEST round $r tests/$t: exit $? in $(( $(date +%s) - s )) s"; tail -3 build/sp1/r7-$r-$t.txt
  done
done
for t in test_chain.py test_refusals_spice.py test_refusals_harness.py; do
  s=$(date +%s)
  (cd /tmp/sp1r7/final && python3 -I -B -m unittest discover -s tests -t . -p $t) > build/sp1/r7-once-$t.txt 2>&1
  echo "TEST once tests/$t: exit $? in $(( $(date +%s) - s )) s"; tail -3 build/sp1/r7-once-$t.txt
done
echo "== breaks $(date)"
python3 -I -B -X pycache_prefix=/tmp/pc7 sp1probe/breaks.py build/sp1/r7-breaks.txt > build/sp1/r7-breaks-console.txt 2>&1
grep -v "^BREAK [EI]" build/sp1/r7-breaks.txt
echo "== C $(date)"
D=/headless/.local/bin:/foss/tools/bin:/foss/tools/sak:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/foss/tools/kactus2:/foss/tools/klayout:/foss/tools/osic-multitool
cp /headless/.spiceinit /tmp/sp1-home-spiceinit
{
python3 -I -B -X pycache_prefix=/tmp/pc7 sp1probe/gate_standin.py pinned
rm -rf /headless/.local/bin ngspice build/ngspice /tmp/sp1marks /tmp/sp1lib
cp /tmp/sp1-home-spiceinit /headless/.spiceinit
env PATH="$D" python3 -I -B -X pycache_prefix=/tmp/pc7 sp1probe/gate_standin.py default
rm -rf /headless/.local/bin ngspice build/ngspice /tmp/sp1marks /tmp/sp1lib
cp /tmp/sp1-home-spiceinit /headless/.spiceinit
} > build/sp1/r7-c.txt 2>&1
grep "simulated\|Error\|marks" build/sp1/r7-c.txt
echo "== smoke $(date)"
(cd /tmp/sp1r7/final && python3 -I -B sim/smoke.py) > build/sp1/r7-smoke-mended.txt 2>&1; echo "mended exit $?"
rm -rf /tmp/sp1r7/old; cp -a /tmp/sp1r7/final /tmp/sp1r7/old; cp sp1probe/spice_old.py /tmp/sp1r7/old/sim/spice.py
(cd /tmp/sp1r7/old && python3 -I -B sim/smoke.py) > build/sp1/r7-smoke-old.txt 2>&1; echo "old exit $?"
if diff build/sp1/r7-smoke-old.txt build/sp1/r7-smoke-mended.txt > build/sp1/r7-smoke-diff.txt; then echo "smoke: the two outputs are identical"; else echo "smoke: they differ:"; cat build/sp1/r7-smoke-diff.txt; fi
wc -l build/sp1/r7-smoke-mended.txt; tail -1 build/sp1/r7-smoke-mended.txt
echo "== gate A control and gates/run $(date)"
s=$(date +%s)
(cd /tmp/sp1r7/final && python3 -I -B tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_clamp --profiles tools/profile/gate/stubs/profiles --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7) > build/sp1/r7-fail_clamp.txt 2>&1
echo "fail_clamp exit $? in $(( $(date +%s) - s )) s"
(cd /tmp/sp1r7/final && python3 -I -B -c "
import importlib.machinery, importlib.util, sys
loader = importlib.machinery.SourceFileLoader('gr', 'gates/run'); spec = importlib.util.spec_from_loader('gr', loader)
m = importlib.util.module_from_spec(spec); loader.exec_module(m)
now = open(sys.argv[1], encoding='utf-8', newline='').read(); kept = open('tools/profile/gate/controls/fail_clamp.txt', encoding='utf-8', newline='').read()
a, b = m.steady(now), m.steady(kept)
d = [i + 1 for i, (x, y) in enumerate(zip(a, b)) if x != y]
print('fail_clamp: %d lines now, %d kept, lines that differ under steady(): %d %s' % (len(a), len(b), len(d) + abs(len(a) - len(b)), d[:10]))
" /foss/designs/build/sp1/r7-fail_clamp.txt)
tail -2 build/sp1/r7-fail_clamp.txt
(cd /tmp/sp1r7/final && python3 -I -B gates/run --no-tests) > build/sp1/r7-gatesrun.txt 2>&1
echo "gates/run --no-tests exit $?"; grep "registry" build/sp1/r7-gatesrun.txt; tail -1 build/sp1/r7-gatesrun.txt
echo "== end $(date)"
