#!/bin/sh
# SP1 run 5, inside the container. Two trees from git archive: /tmp/sp1r5/final (HEAD, d9671cb) and /tmp/sp1r5/seam
# (11cd438). 1) tests/test_env.py and tests/test_sim.py twice on the final tree; 2) the breaks again (on the worktree,
# which is d9671cb plus sp1probe/); 3) test_run.py's four tests that failed in run 4, on both trees, with and without
# -X pycache_prefix; 4) gates/run --no-tests on both trees. Files under build/sp1/.
mkdir -p build/sp1
echo "== start $(date)"
echo "== PATH $PATH"
rm -rf /tmp/sp1r5; mkdir -p /tmp/sp1r5/final /tmp/sp1r5/seam
tar xf sp1probe/final.tar -C /tmp/sp1r5/final
tar xf sp1probe/seam-11cd438.tar -C /tmp/sp1r5/seam
echo "== 1 test_env and test_sim twice on the final tree $(date)"
for r in 1 2; do
  for t in test_env.py test_sim.py; do
    s=$(date +%s)
    (cd /tmp/sp1r5/final && python3 -I -B -m unittest discover -s tests -t . -p $t) > build/sp1/r5-$r-$t.txt 2>&1
    c=$?
    echo "TEST round $r tests/$t: exit $c in $(( $(date +%s) - s )) s"; tail -3 build/sp1/r5-$r-$t.txt
  done
done
echo "== 2 breaks $(date)"
python3 -I -B -X pycache_prefix=/tmp/pc5 sp1probe/breaks.py build/sp1/r5-breaks.txt > build/sp1/r5-breaks-console.txt 2>&1
cat build/sp1/r5-breaks.txt
echo "== 3 test_run.py's four $(date)"
IDS="tests.test_run.TheOneCommand.test_a_compiled_file_cannot_stand_in_for_a_gates_source tests.test_run.TheOneCommand.test_a_compiled_file_cannot_stand_in_for_one_of_the_leads_tests tests.test_run.SomeGatesAndManyAtOnce.test_with_jobs_a_compiled_file_still_cannot_stand_in_for_a_gates_source tests.test_run.SomeGatesAndManyAtOnce.test_with_jobs_the_tree_is_cleared_before_every_control_as_in_a_serial_run"
for tree in final seam; do
  s=$(date +%s)
  (cd /tmp/sp1r5/$tree && python3 -I -B -c "import sys, unittest; sys.path.insert(0, '.'); unittest.main(module=None, argv=['t', '-v'] + sys.argv[1:])" $IDS) > build/sp1/r5-four-$tree-plain.txt 2>&1
  echo "FOUR $tree, python3 -I -B: exit $? in $(( $(date +%s) - s )) s"; tail -4 build/sp1/r5-four-$tree-plain.txt
  s=$(date +%s)
  (cd /tmp/sp1r5/$tree && python3 -I -B -X pycache_prefix=/tmp/pc5-$tree -c "import sys, unittest; sys.path.insert(0, '.'); unittest.main(module=None, argv=['t', '-v'] + sys.argv[1:])" $IDS) > build/sp1/r5-four-$tree-prefix.txt 2>&1
  echo "FOUR $tree, python3 -I -B -X pycache_prefix: exit $? in $(( $(date +%s) - s )) s"; tail -4 build/sp1/r5-four-$tree-prefix.txt
done
echo "== 4 gates/run --no-tests on both trees $(date)"
for tree in final seam; do
  (cd /tmp/sp1r5/$tree && python3 -I -B gates/run --no-tests) > build/sp1/r5-gatesrun-$tree.txt 2>&1
  echo "GATES/RUN $tree: exit $?"
done
if diff build/sp1/r5-gatesrun-seam.txt build/sp1/r5-gatesrun-final.txt > build/sp1/r5-gatesrun-diff.txt; then echo "gates/run: the two outputs are identical"; else echo "gates/run: they differ:"; cat build/sp1/r5-gatesrun-diff.txt; fi
tail -2 build/sp1/r5-gatesrun-final.txt
echo "== end $(date)"
