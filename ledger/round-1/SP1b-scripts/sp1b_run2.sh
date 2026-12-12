#!/bin/sh
# SP1b run 2, inside the container, on the commit of the copy: the quick tests that reach sim.spice, the new tests
# without the mend and the breaks, B.1's trace, B.2's plants, smoke against 01aca42's spice.py, gate A's fail_clamp.
mkdir -p build/sp1b
echo "== start $(date)"
echo "== uptime $(uptime)"
echo "== PATH $PATH"
for t in test_sim.py test_env.py test_chain.py test_refusals_spice.py test_refusals_harness.py test_refusals_env.py; do
  s=$(date +%s)
  python3 -I -B -m unittest discover -s tests -t . -p $t > build/sp1b/r2-$t.txt 2>&1
  echo "TEST tests/$t: exit $? in $(( $(date +%s) - s )) s"; tail -3 build/sp1b/r2-$t.txt
done
echo "== breaks $(date) $(uptime)"
python3 -I -B sp1probe/sp1b_breaks.py build/sp1b/r2-breaks.txt > build/sp1b/r2-breaks-console.txt 2>&1
echo "breaks exit $?"
grep -v "^    " build/sp1b/r2-breaks.txt
tail -3 build/sp1b/r2-breaks-console.txt
echo "== B1 trace $(date) $(uptime)"
python3 -I -B sp1probe/sp1b_plants.py trace build/sp1b/r2-b1.txt > build/sp1b/r2-b1-console.txt 2>&1
echo "trace exit $?"; cat build/sp1b/r2-b1.txt; tail -3 build/sp1b/r2-b1-console.txt
echo "== B2 plants $(date) $(uptime)"
for m in list before after tmphome; do
  python3 -I -B sp1probe/sp1b_plants.py $m build/sp1b/r2-b2.txt > build/sp1b/r2-b2-$m-console.txt 2>&1
  echo "plants $m exit $?"; tail -3 build/sp1b/r2-b2-$m-console.txt
done
cat build/sp1b/r2-b2.txt
echo "== leftovers in /tmp: $(ls -d /tmp/openphy-sim-* 2>/dev/null | wc -l)"
echo "== smoke $(date) $(uptime)"
python3 -I -B sim/smoke.py > build/sp1b/r2-smoke-mended.txt 2>&1; echo "mended exit $?"
rm -rf /tmp/sp1b-old; mkdir -p /tmp/sp1b-old; cp -a . /tmp/sp1b-old/ 2>/dev/null; rm -rf /tmp/sp1b-old/build
cp sp1probe/spice_01aca42.py /tmp/sp1b-old/sim/spice.py
(cd /tmp/sp1b-old && python3 -I -B sim/smoke.py) > build/sp1b/r2-smoke-old.txt 2>&1; echo "01aca42 exit $?"
if diff build/sp1b/r2-smoke-old.txt build/sp1b/r2-smoke-mended.txt > build/sp1b/r2-smoke-diff.txt; then echo "smoke: the two outputs are identical"; else echo "smoke: they differ:"; cat build/sp1b/r2-smoke-diff.txt; fi
wc -l build/sp1b/r2-smoke-mended.txt; tail -1 build/sp1b/r2-smoke-mended.txt
echo "== gate A fail_clamp $(date) $(uptime)"
s=$(date +%s)
python3 -I -B tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_clamp --profiles tools/profile/gate/stubs/profiles --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7 > build/sp1b/r2-fail_clamp.txt 2>&1
echo "fail_clamp exit $? in $(( $(date +%s) - s )) s"
python3 -I -B -c "
import importlib.machinery, importlib.util, sys
loader = importlib.machinery.SourceFileLoader('gr', 'gates/run'); spec = importlib.util.spec_from_loader('gr', loader)
m = importlib.util.module_from_spec(spec); loader.exec_module(m)
now = open(sys.argv[1], encoding='utf-8', newline='').read(); kept = open('tools/profile/gate/controls/fail_clamp.txt', encoding='utf-8', newline='').read()
a, b = m.steady(now), m.steady(kept)
d = [i + 1 for i, (x, y) in enumerate(zip(a, b)) if x != y]
print('fail_clamp: %d lines now, %d kept, lines that differ under steady(): %d %s' % (len(a), len(b), len(d) + abs(len(a) - len(b)), d[:10]))
" build/sp1b/r2-fail_clamp.txt
tail -2 build/sp1b/r2-fail_clamp.txt
echo "== leftovers in /tmp: $(ls -d /tmp/openphy-sim-* 2>/dev/null | wc -l)"
echo "== uptime $(uptime)"
echo "== end $(date)"
