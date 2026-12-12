#!/bin/sh
# SP1b run 3, inside the container, on the final commit: test_sim, the new tests without the mend and the breaks,
# B.2's plants again (list, after; the log now looked at for the mark), test_refusals_run, test_run under timeout.
mkdir -p build/sp1b
echo "== start $(date)"
echo "== uptime $(uptime)"
s=$(date +%s)
python3 -I -B -m unittest discover -s tests -t . -p test_sim.py > build/sp1b/r3-test_sim.py.txt 2>&1
echo "TEST tests/test_sim.py: exit $? in $(( $(date +%s) - s )) s"; tail -3 build/sp1b/r3-test_sim.py.txt
echo "== breaks $(date) $(uptime)"
python3 -I -B sp1probe/sp1b_breaks.py build/sp1b/r3-breaks.txt > build/sp1b/r3-breaks-console.txt 2>&1
echo "breaks exit $?"
grep -v "^    " build/sp1b/r3-breaks.txt | cut -c1-400
tail -3 build/sp1b/r3-breaks-console.txt
echo "== B2 plants $(date) $(uptime)"
for m in list after; do
  python3 -I -B sp1probe/sp1b_plants.py $m build/sp1b/r3-b2.txt > build/sp1b/r3-b2-$m-console.txt 2>&1
  echo "plants $m exit $?"; tail -3 build/sp1b/r3-b2-$m-console.txt
done
cat build/sp1b/r3-b2.txt
echo "== leftovers in /tmp: $(ls -d /tmp/openphy-sim-* 2>/dev/null | wc -l)"
echo "== test_refusals_run $(date) $(uptime)"
s=$(date +%s)
python3 -I -B -m unittest discover -s tests -t . -p test_refusals_run.py > build/sp1b/r3-test_refusals_run.py.txt 2>&1
echo "TEST tests/test_refusals_run.py: exit $? in $(( $(date +%s) - s )) s"; tail -3 build/sp1b/r3-test_refusals_run.py.txt
echo "== test_run $(date) $(uptime)"
s=$(date +%s)
timeout 1500 python3 -I -B -m unittest discover -s tests -t . -p test_run.py -v > build/sp1b/r3-test_run.py.txt 2>&1
echo "TEST tests/test_run.py: exit $? in $(( $(date +%s) - s )) s"; tail -5 build/sp1b/r3-test_run.py.txt
grep -c "\.\.\. ok$" build/sp1b/r3-test_run.py.txt
grep "\.\.\. \(FAIL\|ERROR\)$" build/sp1b/r3-test_run.py.txt | head
echo "== leftovers in /tmp: $(ls -d /tmp/openphy-sim-* 2>/dev/null | wc -l)"
echo "== uptime $(uptime)"
echo "== end $(date)"
