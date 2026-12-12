#!/bin/sh
# SP1 run 10, inside the container, on the final commit (code as d9671cb; text added to README.md and to sim/spice.py's
# docstring): the tests that reach sim.spice or env/run quickly, twice for test_env/test_sim, and the breaks.
mkdir -p build/sp1
echo "== start $(date)"
echo "== PATH $PATH"
rm -rf /tmp/sp1r10; mkdir -p /tmp/sp1r10/final
tar xf sp1probe/final10.tar -C /tmp/sp1r10/final
for r in 1 2; do
  for t in test_env.py test_sim.py; do
    s=$(date +%s)
    (cd /tmp/sp1r10/final && python3 -I -B -m unittest discover -s tests -t . -p $t) > build/sp1/r10-$r-$t.txt 2>&1
    echo "TEST round $r tests/$t: exit $? in $(( $(date +%s) - s )) s"; tail -3 build/sp1/r10-$r-$t.txt
  done
done
for t in test_chain.py test_refusals_spice.py test_refusals_harness.py test_refusals_env.py; do
  s=$(date +%s)
  (cd /tmp/sp1r10/final && python3 -I -B -m unittest discover -s tests -t . -p $t) > build/sp1/r10-once-$t.txt 2>&1
  echo "TEST once tests/$t: exit $? in $(( $(date +%s) - s )) s"; tail -3 build/sp1/r10-once-$t.txt
done
echo "== breaks $(date)"
python3 -I -B -X pycache_prefix=/tmp/pc10 sp1probe/breaks.py build/sp1/r10-breaks.txt > build/sp1/r10-breaks-console.txt 2>&1
grep -v "^BREAK " build/sp1/r10-breaks.txt
grep -c "| ASSERTION |" build/sp1/r10-breaks.txt
echo "== smoke $(date)"
(cd /tmp/sp1r10/final && python3 -I -B sim/smoke.py) > build/sp1/r10-smoke.txt 2>&1; echo "smoke exit $?"; tail -1 build/sp1/r10-smoke.txt
echo "== end $(date)"
