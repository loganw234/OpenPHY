#!/bin/sh
# SP1b run 1, inside the container, on 01aca42: which directory each relative lookup follows (sp1b_dirs.py).
mkdir -p build/sp1b
echo "== start $(date)"
echo "== uptime $(uptime)"
echo "== PATH $PATH"
python3 -I -B sp1probe/sp1b_dirs.py build/sp1b/r1-dirs.txt > build/sp1b/r1-dirs-console.txt 2>&1
echo "sp1b_dirs.py exit $?"
cat build/sp1b/r1-dirs.txt
tail -5 build/sp1b/r1-dirs-console.txt
echo "== uptime $(uptime)"
echo "== end $(date)"
