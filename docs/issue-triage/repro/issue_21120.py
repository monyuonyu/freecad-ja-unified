# Issue 21120: PartDesign AdditivePipe whose spine is a Part Section (contains an arc of ellipse) freezes
# FreeCAD on recompute with Mode Standard/Frenet (reporter's model.FCStd).
# The recompute runs in a forked child; the parent waits up to LIMIT seconds and kills the child if it hangs.
# Reproduced = the recompute does not finish within LIMIT seconds (or the result is invalid).
import FreeCAD as App, os, sys, time, json, tempfile
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
LIMIT = 240
path = os.path.join(os.environ["TRIAGE_DL"], "21120", "model.FCStd")
results = {}
for mode, frenet in (("Standard", False), ("Frenet", True)):
    out = tempfile.mktemp()
    t0 = time.time()
    pid = os.fork()
    if pid == 0:
        try:
            doc = App.openDocument(path)
            pipe = doc.getObject("AdditivePipe")
            pipe.Mode = mode if mode != "Frenet" else "Frenet"
            pipe.touch()
            doc.recompute()
            s = pipe.Shape
            r = {"state": list(pipe.State), "null": s.isNull(),
                 "valid": (not s.isNull()) and s.isValid(), "vol": (0 if s.isNull() else s.Volume)}
        except Exception as e:
            r = {"error": repr(e)}
        open(out, "w").write(json.dumps(r))
        os._exit(0)
    while time.time() - t0 < LIMIT:
        done, _ = os.waitpid(pid, os.WNOHANG)
        if done:
            break
        time.sleep(1)
    else:
        os.kill(pid, 9)
        os.waitpid(pid, 0)
        results[mode] = {"hang": True}
        P(mode, "did not finish within", LIMIT, "s (child killed)")
        continue
    r = json.load(open(out)) if os.path.exists(out) else {"error": "no output (child crashed)"}
    r["seconds"] = round(time.time() - t0, 1)
    results[mode] = r
    P(mode, r)
bad = [m for m, r in results.items() if r.get("hang") or r.get("error") or not r.get("valid")]
neg = [m for m, r in results.items() if r.get("vol", 0) < 0]
P(("REPRODUCED (" + ", ".join(bad) + " hang or give no valid solid)") if bad
  else "NOT_REPRODUCED (both modes recompute to a valid solid within %d s, no hang)" % LIMIT
  + ((" -- note: inside-out solid (negative volume) in " + ", ".join(neg)) if neg else ""))
