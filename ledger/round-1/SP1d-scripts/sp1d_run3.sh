#!/bin/sh
# SP1d run 3, inside the container (commit in sp1probe/final.tar): the four test files twice on the last commit, and
# the breaks of sim/spice.py (S, K, B) again, S15 and B10 among them.
mkdir -p build/sp1d
echo "== start $(date)"
echo "== uptime $(uptime)"
rm -rf /tmp/sp1d-clean; mkdir -p /tmp/sp1d-clean; tar xf sp1probe/final.tar -C /tmp/sp1d-clean
for pass in 1 2; do
  for t in test_env.py test_sim.py test_refusals_spice.py test_chain.py; do
    s=$(date +%s)
    (cd /tmp/sp1d-clean && python3 -I -B -m unittest discover -s tests -t . -p $t) > build/sp1d/3-$pass-$t.txt 2>&1
    echo "TEST pass $pass tests/$t: exit $? in $(( $(date +%s) - s )) s"; tail -3 build/sp1d/3-$pass-$t.txt
    grep -A12 "^\(FAIL\|ERROR\):" build/sp1d/3-$pass-$t.txt | head -60
  done
done
rm -rf /tmp/sp1d-clean; mkdir -p /tmp/sp1d-clean; tar xf sp1probe/final.tar -C /tmp/sp1d-clean
echo "== breaks $(date) $(uptime)"
(cd /tmp/sp1d-clean && python3 -I -B /foss/designs/sp1probe/sp1d_breaks.py /foss/designs/build/sp1d/3-breaks.txt /foss/designs/sp1probe S K B) > build/sp1d/3-breaks-console.txt 2>&1
echo "breaks exit $?"; cut -c1-260 build/sp1d/3-breaks.txt | grep -v "^    "; tail -3 build/sp1d/3-breaks-console.txt
echo "== uptime $(uptime)"
echo "== end $(date)"
