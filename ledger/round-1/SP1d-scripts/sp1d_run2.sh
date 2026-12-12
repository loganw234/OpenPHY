#!/bin/sh
# SP1d run 2, inside the container the env/run under test starts (commit in sp1probe/final.tar): the hole remade and
# closed, an empty Popen, the four test files twice, test_refusals_spice without the simulator on PATH (this commit's
# and 6e1009b's), the breaks, then test_run once; each on a clean extract.
mkdir -p build/sp1d
echo "== start $(date)"
echo "== uptime $(uptime)"
python3 -I -B sp1probe/sp1d_hole.py build/sp1d/2-hole.txt > build/sp1d/2-hole-console.txt 2>&1
echo "hole exit $?"; cat build/sp1d/2-hole.txt; tail -3 build/sp1d/2-hole-console.txt
echo "== Popen([]):"; python3 -I -c "import subprocess
try:
    subprocess.Popen([])
except Exception as e:
    print(type(e).__name__, e)"
rm -rf /tmp/sp1d-clean; mkdir -p /tmp/sp1d-clean; tar xf sp1probe/final.tar -C /tmp/sp1d-clean
for pass in 1 2; do
  for t in test_env.py test_sim.py test_refusals_spice.py test_chain.py; do
    s=$(date +%s)
    (cd /tmp/sp1d-clean && python3 -I -B -m unittest discover -s tests -t . -p $t -v) > build/sp1d/2-$pass-$t.txt 2>&1
    echo "TEST pass $pass tests/$t: exit $? in $(( $(date +%s) - s )) s"; tail -3 build/sp1d/2-$pass-$t.txt
    grep "skipped" build/sp1d/2-$pass-$t.txt | head -3
    grep -A12 "^\(FAIL\|ERROR\):" build/sp1d/2-$pass-$t.txt | head -60
  done
done
echo "== test_refusals_spice with PATH=/usr/bin:/bin (no ngspice on it): this commit's"
(cd /tmp/sp1d-clean && PATH=/usr/bin:/bin python3 -I -B -m unittest discover -s tests -t . -p test_refusals_spice.py) > build/sp1d/2-nosim-new.txt 2>&1
echo "exit $?"; tail -3 build/sp1d/2-nosim-new.txt
echo "== the same, with 6e1009b's tests/test_refusals_spice.py"
cp sp1probe/test_refusals_spice_6e1009b.py /tmp/sp1d-clean/tests/test_refusals_spice.py
(cd /tmp/sp1d-clean && PATH=/usr/bin:/bin python3 -I -B -m unittest discover -s tests -t . -p test_refusals_spice.py) > build/sp1d/2-nosim-old.txt 2>&1
echo "exit $?"; tail -3 build/sp1d/2-nosim-old.txt
rm -rf /tmp/sp1d-clean; mkdir -p /tmp/sp1d-clean; tar xf sp1probe/final.tar -C /tmp/sp1d-clean
echo "== breaks $(date) $(uptime)"
(cd /tmp/sp1d-clean && python3 -I -B /foss/designs/sp1probe/sp1d_breaks.py /foss/designs/build/sp1d/2-breaks.txt /foss/designs/sp1probe) > build/sp1d/2-breaks-console.txt 2>&1
echo "breaks exit $?"; cut -c1-330 build/sp1d/2-breaks.txt | grep -v "^    "; tail -3 build/sp1d/2-breaks-console.txt
rm -rf /tmp/sp1d-clean; mkdir -p /tmp/sp1d-clean; tar xf sp1probe/final.tar -C /tmp/sp1d-clean
echo "== test_run $(date) $(uptime)"
s=$(date +%s)
(cd /tmp/sp1d-clean && timeout 2700 python3 -I -B -m unittest discover -s tests -t . -p test_run.py) > build/sp1d/2-test_run.txt 2>&1
echo "TEST tests/test_run.py: exit $? in $(( $(date +%s) - s )) s"; tail -4 build/sp1d/2-test_run.txt
grep "^\(FAIL\|ERROR\):" build/sp1d/2-test_run.txt | head
echo "== leftover /tmp/openphy-sim-*: $(ls -d /tmp/openphy-sim-* 2>/dev/null | wc -l)"
echo "== uptime $(uptime)"
echo "== end $(date)"
