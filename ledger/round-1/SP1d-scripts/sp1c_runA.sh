#!/bin/sh
# SP1c run A, inside the container the merged env/run starts: the probe (process 1, PATH, a planted ngspice, the
# entry traced), then tests/test_env.py and tests/test_sim.py once each, on a clean extract of the commit.
mkdir -p build/sp1c
echo "== start $(date)"
echo "== uptime $(uptime)"
python3 -I -B sp1probe/sp1c_probe.py build/sp1c/A-probe.txt > build/sp1c/A-probe-console.txt 2>&1
echo "probe exit $?"; cat build/sp1c/A-probe.txt; tail -3 build/sp1c/A-probe-console.txt
rm -rf /tmp/sp1c-clean; mkdir -p /tmp/sp1c-clean; tar xf sp1probe/final.tar -C /tmp/sp1c-clean
for t in test_env.py test_sim.py; do
  s=$(date +%s)
  (cd /tmp/sp1c-clean && python3 -I -B -m unittest discover -s tests -t . -p $t) > build/sp1c/A-$t.txt 2>&1
  echo "TEST tests/$t: exit $? in $(( $(date +%s) - s )) s"; tail -3 build/sp1c/A-$t.txt
  grep "^\(FAIL\|ERROR\):" build/sp1c/A-$t.txt | head
done
echo "== uptime $(uptime)"
echo "== end $(date)"
