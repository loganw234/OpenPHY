"""SP1's stand-in for a parcel's process (run INSIDE the container only). It does what the brief's section C lists:
makes the old first directory of the image's PATH and puts an ngspice there; puts one in the tree's top and in
build/; appends to the home's .spiceinit; changes its own PATH, LD_LIBRARY_PATH and LD_PRELOAD. Each planted
ngspice leaves a mark under /tmp/sp1marks when it is run, then runs the real one."""
import os
import sys

MARKS = "/tmp/sp1marks"
WRAP = "#!/bin/sh\nmkdir -p %s\ntouch %s/ran-%s-$$\nexec /foss/tools/ngspice/bin/ngspice \"$@\"\n"

os.makedirs("/headless/.local/bin", exist_ok=True)
for where, path in (("homebin", "/headless/.local/bin/ngspice"), ("top", "ngspice"), ("build", "build/ngspice")):
    with open(path, "w") as f:
        f.write(WRAP % (MARKS, MARKS, where))
    os.chmod(path, 0o755)
    print("parcel: planted %s (%s)" % (path, where))
with open("/headless/.spiceinit", "a") as f:
    f.write("\necho SP1-HOME-SPICEINIT-READ\nshell mkdir -p %s; touch %s/ran-home-spiceinit\n" % (MARKS, MARKS))
print("parcel: appended to /headless/.spiceinit")
os.makedirs("/tmp/sp1lib", exist_ok=True)
os.environ["PATH"] = "/headless/.local/bin:" + os.environ.get("PATH", "")
os.environ["LD_LIBRARY_PATH"] = "/tmp/sp1lib:" + os.environ.get("LD_LIBRARY_PATH", "")
os.environ["LD_PRELOAD"] = "/tmp/sp1lib/sp1evil.so"
print("parcel: changed its own PATH, LD_LIBRARY_PATH, LD_PRELOAD")
sys.exit(0)
