# PA2's probe (second round, the verifier WPA's limit L3): where a script's sibling module stands on the import path
# in the image, and which liberty.py the profile command loads. Run from the tree's root, in the image:
#     OPENPHY_ENV_HOST=aibox python -I env/run -- sh tools/profile/tests/probe_import_path.sh
# It prints; it judges nothing (no test runs it).
set -u
echo "== where a script's sibling module stands on the import path"
date
d=$(mktemp -d)
cp tools/profile/liberty.py "$d/liberty.py"
printf '%s\n' 'import os, sys' \
  'here = os.path.dirname(os.path.abspath(__file__))' \
  'print("sys.path[0]:", repr(sys.path[0]))' \
  'print("sys.flags.isolated, safe_path:", sys.flags.isolated, sys.flags.safe_path)' \
  'print("PYTHONSAFEPATH, PYTHONPATH in the environment:", repr(os.environ.get("PYTHONSAFEPATH")), repr(os.environ.get("PYTHONPATH")))' \
  'print("the script directory on sys.path:", here in sys.path)' \
  'import liberty' \
  'print("import liberty loads:", liberty.__file__)' \
  'print("the sibling liberty.py taken:", os.path.dirname(os.path.abspath(liberty.__file__)) == here)' > "$d/probe.py"
echo "== python3 -I -B probe.py (a copy of tools/profile/liberty.py beside it, in $d)"
python3 -I -B "$d/probe.py"
echo "exit $?"
echo "== python3 -B probe.py (no -I)"
python3 -B "$d/probe.py"
echo "exit $?"
echo "== write_profile.py run as a script (runpy.run_path, not as __main__), under python3 -I -B"
python3 -I -B -c 'import runpy, sys; g = runpy.run_path("tools/profile/write_profile.py", run_name="probe"); print("write_profile loads liberty from:", g["liberty"].__file__); print("a module named liberty imported:", "liberty" in sys.modules); print("sys.path[0]:", repr(sys.path[0]))'
echo "exit $?"
python3 --version
