#!/bin/sh
# SP1b run 4, inside the container: test_refusals_run and test_run on a clean tree of the final commit (git archive,
# no sp1probe/ and no build/: run 3 ran them in a copy that held sp1probe/, which the registry check refuses).
mkdir -p build/sp1b
echo "== start $(date)"
echo "== uptime $(uptime)"
rm -rf /tmp/sp1b-clean; mkdir -p /tmp/sp1b-clean
tar xf sp1probe/final.tar -C /tmp/sp1b-clean
ls -a /tmp/sp1b-clean | tr '\n' ' '; echo
echo "== test_refusals_run $(date) $(uptime)"
s=$(date +%s)
(cd /tmp/sp1b-clean && python3 -I -B -m unittest discover -s tests -t . -p test_refusals_run.py) > build/sp1b/r4-test_refusals_run.py.txt 2>&1
echo "TEST tests/test_refusals_run.py: exit $? in $(( $(date +%s) - s )) s"; tail -3 build/sp1b/r4-test_refusals_run.py.txt
echo "== test_run $(date) $(uptime)"
s=$(date +%s)
(cd /tmp/sp1b-clean && timeout 1500 python3 -I -B -m unittest discover -s tests -t . -p test_run.py -v) > build/sp1b/r4-test_run.py.txt 2>&1
echo "TEST tests/test_run.py: exit $? in $(( $(date +%s) - s )) s"; tail -5 build/sp1b/r4-test_run.py.txt
echo "ok lines: $(grep -c '\.\.\. ok$' build/sp1b/r4-test_run.py.txt)"
grep "\.\.\. \(FAIL\|ERROR\)$" build/sp1b/r4-test_run.py.txt | head -20
grep "^\(FAIL\|ERROR\):" build/sp1b/r4-test_run.py.txt build/sp1b/r4-test_refusals_run.py.txt | head -20
echo "== leftovers in /tmp: $(ls -d /tmp/openphy-sim-* 2>/dev/null | wc -l)"
echo "== uptime $(uptime)"
echo "== end $(date)"
