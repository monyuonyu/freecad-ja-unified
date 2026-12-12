# FreeCAD の外から見張る。心拍（hunt.py が 100 ms ごとに書く）が止まったら、
# gdb で主スレッドの C++ の呼び出し場所を書き出す。止まりが長いほど何度も取る。
#   python3 sampler.py <FH_OUT> [hang_seconds]
# GIL を持ったまま C++ に居ても取れるよう、FreeCAD の外のプロセスにしてある。
# sudo は要らない（hunt.py が PR_SET_PTRACER で許可を出す）。
import os
import subprocess
import sys
import time

OUT = sys.argv[1]
HANG = float(sys.argv[2]) if len(sys.argv) > 2 else 300.0
STALE = 0.7       # これより長く心拍が止まったら取る
EVERY = 1.5       # 同じ止まりの中では、この間隔で取り直す
LOG = open(os.path.join(OUT, "gdbstacks.txt"), "a")


def read(name, default=""):
    try:
        with open(os.path.join(OUT, name)) as f:
            return f.read().strip()
    except OSError:
        return default


def gdb(pid, all_threads=False):
    cmd = ["gdb", "-p", pid, "-batch", "-nx",
           "-ex", "set pagination off", "-ex", "set print frame-arguments none"]
    cmd += ["-ex", "thread apply all bt 25"] if all_threads else ["-ex", "thread 1", "-ex", "bt 40"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return r.stdout
    except Exception as e:  # noqa: BLE001
        return "gdb failed: %s" % e


last_sample = 0.0
while True:
    time.sleep(0.2)
    pid = read("pid")
    if not pid:
        continue
    if not os.path.exists("/proc/" + pid):
        break
    try:
        beat = float(read("beat", "0") or 0)
    except ValueError:
        continue
    if beat == 0:
        continue
    stale = time.time() - beat
    if stale < STALE or time.time() - last_sample < EVERY:
        continue
    step = read("step")
    if stale > HANG:
        LOG.write("### HANG %.0fs in %s\n%s\n" % (stale, step, gdb(pid, True)))
        LOG.flush()
        subprocess.run(["kill", "-9", pid])
        break
    t = time.time()
    out = gdb(pid)
    frames = [ln for ln in out.splitlines() if ln.startswith("#")]
    LOG.write("### %s stale=%.1fs\n%s\n" % (step, stale, "\n".join(frames)))
    LOG.flush()
    last_sample = time.time()
    # gdb が止めていた時間は、FreeCAD のせいにしない
    with open(os.path.join(OUT, "gdbpause"), "a") as f:
        f.write("%.3f %.3f\n" % (t, last_sample - t))
