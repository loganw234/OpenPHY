#!/bin/sh
# SP1d run 1, inside the container the env/run under test starts: the facts again under the mend, the hole remade
# and closed, then test_env and test_sim once each on a clean extract.
mkdir -p build/sp1d
echo "== start $(date)"
echo "== uptime $(uptime)"
python3 -I -B sp1probe/sp1d_facts.py build/sp1d/1-facts.txt > build/sp1d/1-facts-console.txt 2>&1
echo "facts exit $?"
python3 -I -B sp1probe/sp1d_hole.py build/sp1d/1-hole.txt > build/sp1d/1-hole-console.txt 2>&1
echo "hole exit $?"; cat build/sp1d/1-hole.txt; tail -3 build/sp1d/1-hole-console.txt
rm -rf /tmp/sp1d-clean; mkdir -p /tmp/sp1d-clean; tar xf sp1probe/final.tar -C /tmp/sp1d-clean
for t in test_env.py test_sim.py; do
  s=$(date +%s)
  (cd /tmp/sp1d-clean && python3 -I -B -m unittest discover -s tests -t . -p $t) > build/sp1d/1-$t.txt 2>&1
  echo "TEST tests/$t: exit $? in $(( $(date +%s) - s )) s"; tail -3 build/sp1d/1-$t.txt
  grep -A12 "^\(FAIL\|ERROR\):" build/sp1d/1-$t.txt | head -80
done
echo "== uptime $(uptime)"
echo "== end $(date)"
