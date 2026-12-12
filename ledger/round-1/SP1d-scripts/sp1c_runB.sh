#!/bin/sh
# SP1c run B, inside the container the merged env/run starts, on a clean extract of the commit: the entry traced
# with the image's PATH, test_env and test_sim (second time), test_refusals_spice, test_chain, the breaks, test_run.
mkdir -p build/sp1c
echo "== start $(date)"
echo "== uptime $(uptime)"
python3 -I -B sp1probe/sp1c_trace.py build/sp1c/B-trace.txt > build/sp1c/B-trace-console.txt 2>&1
echo "trace exit $?"; cut -c1-300 build/sp1c/B-trace.txt; tail -3 build/sp1c/B-trace-console.txt
rm -rf /tmp/sp1c-clean; mkdir -p /tmp/sp1c-clean; tar xf sp1probe/final.tar -C /tmp/sp1c-clean
for t in test_env.py test_sim.py test_refusals_spice.py test_chain.py; do
  s=$(date +%s)
  (cd /tmp/sp1c-clean && python3 -I -B -m unittest discover -s tests -t . -p $t) > build/sp1c/B-$t.txt 2>&1
  echo "TEST tests/$t: exit $? in $(( $(date +%s) - s )) s"; tail -3 build/sp1c/B-$t.txt
  grep "^\(FAIL\|ERROR\):" build/sp1c/B-$t.txt | head
done
echo "== breaks $(date) $(uptime)"
(cd /tmp/sp1c-clean && python3 -I -B /foss/designs/sp1probe/sp1c_breaks.py /foss/designs/build/sp1c/B-breaks.txt /foss/designs/sp1probe) > build/sp1c/B-breaks-console.txt 2>&1
echo "breaks exit $?"; cut -c1-400 build/sp1c/B-breaks.txt | grep -v "^    "; tail -3 build/sp1c/B-breaks-console.txt
echo "== test_run $(date) $(uptime)"
s=$(date +%s)
(cd /tmp/sp1c-clean && timeout 2700 python3 -I -B -m unittest discover -s tests -t . -p test_run.py) > build/sp1c/B-test_run.py.txt 2>&1
echo "TEST tests/test_run.py: exit $? in $(( $(date +%s) - s )) s"; tail -4 build/sp1c/B-test_run.py.txt
grep "^\(FAIL\|ERROR\):" build/sp1c/B-test_run.py.txt | head -20
echo "== uptime $(uptime)"
echo "== end $(date)"
