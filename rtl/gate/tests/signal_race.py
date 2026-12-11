"""GD10 A.1 probe: a signal sent to the gate at a random moment while it starts tools one after another must leave no
tool running. Each trial starts the gate (check.cli, the path `check.py` itself takes) in a process of its own, with
check.main replaced by a loop that starts a stand-in tool (sleep with a mark of this probe) under a limit of 0.05 s again
and again, sends it a signal 0.05 to 0.6 s after the start, waits for it to end (if it does not end in 5 s, sends
SIGTERM and waits again), and then looks in /proc for any process
with the mark. Such a process is counted and then killed by the PID this probe read for it.

    python3 -I -B rtl/gate/tests/signal_race.py GATE_DIR TRIALS MODE      (in the image; brief-GD10 A.1)
         MODE: fixed (the gate as it is) or race (the hold-off removed)
"""
import collections, os, random, signal, subprocess, sys, tempfile, time

gate, trials, mode = sys.argv[1], int(sys.argv[2]), sys.argv[3]
MARK = "3601.%d" % os.getpid()
CHILD = r'''
import os, subprocess, sys
sys.path.insert(0, sys.argv[1])
import check as C
mode, mark = sys.argv[2], sys.argv[3]
if mode == "race":
    C.signal.pthread_sigmask = lambda how, mask: set()      # the hold-off taken out: the race as round 9 had it
def loop(argv):
    while True:
        try:
            C.tool_run(["sleep", mark], timeout=0.05)
        except subprocess.TimeoutExpired:
            pass
C.main = loop
sys.exit(C.cli([]))
'''
SIGS = ["SIGTERM", "SIGINT", "SIGHUP", "SIGQUIT", "SIGUSR1", "SIGUSR2", "SIGALRM", "SIGRTMIN"] if mode == "fixed" else ["SIGTERM"]


def marked():
    out = []
    for p in os.listdir("/proc"):
        if p.isdigit():
            try:
                with open("/proc/%s/cmdline" % p, "rb") as f:
                    argv = f.read().split(b"\0")
                with open("/proc/%s/stat" % p, "rb") as f:
                    st = f.read().rsplit(b")", 1)[1].split()[0]
            except OSError:
                continue
            if len(argv) > 1 and argv[0].endswith(b"sleep") and argv[1] == MARK.encode() and st != b"Z":
                out.append(int(p))
    return out


rng = random.Random(10)
codes = collections.Counter()
left_trials = []
started = time.time()
load0 = open("/proc/loadavg").read().split()[:3]
child = os.path.join(tempfile.mkdtemp(prefix="gateD_race_"), "race_child.py")
with open(child, "w") as f:
    f.write(CHILD)
for i in range(trials):
    name = SIGS[i % len(SIGS)]
    p = subprocess.Popen([sys.executable, "-I", "-B", child, gate, mode, MARK], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(rng.uniform(0.05, 0.6))
    os.kill(p.pid, getattr(signal, name))
    try:
        rc = p.wait(5)
    except subprocess.TimeoutExpired:
        # the signal did not end the gate (one ignored when the gate started, sent before run() catches it): it goes on,
        # so it is sent SIGTERM, which it catches, and the trial is counted under both
        os.kill(p.pid, signal.SIGTERM)
        try:
            rc = "did not end; then SIGTERM: %s" % p.wait(30)
        except subprocess.TimeoutExpired:
            p.kill()
            rc = "did not end, nor on SIGTERM: killed"
    codes[(name, rc)] += 1
    time.sleep(0.02)
    left = marked()
    if left:
        left_trials.append((i, name, rc, left))
        for q in left:
            try:
                os.kill(q, signal.SIGKILL)
            except OSError:
                pass
os.remove(child)
os.rmdir(os.path.dirname(child))
print("mode", mode, "trials", trials, "seconds %.0f" % (time.time() - started))
print("load at start", " ".join(load0), "at end", " ".join(open("/proc/loadavg").read().split()[:3]))
for k in sorted(codes, key=str):
    print("exit", k[0], k[1], codes[k])
print("trials that left a marked process:", len(left_trials))
for t in left_trials[:20]:
    print("  trial %d %s exit %s left %s" % t)
print("marked processes at the very end:", marked())
