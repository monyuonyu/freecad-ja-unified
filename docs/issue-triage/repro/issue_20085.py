# Issue 20085: filleting the four rim edges of a square pocket cut into a rounded (filleted) cube freezes FreeCAD
# (reporter's "RoundedCude Filets freeze.FCStd"). The rim edges are the edges added by the Pocket that lie on
# the faces of the rounded cube before the pocket and on the faces of the pocket's tool shape (AddSubShape). makeFillet runs in a forked child; the parent waits up to
# LIMIT seconds and kills the child if it hangs.
# Reproduced = the fillet does not finish within LIMIT seconds (or gives no valid solid).
import FreeCAD as App, Part, os, sys, time, json, tempfile
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
LIMIT = 240
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "20085", "RoundedCude Filets freeze.FCStd"))
doc.recompute()
P("objects", [(o.Name, o.TypeId) for o in doc.Objects])
before = doc.getObject("Fillet").Shape
after = doc.getObject("Pocket").Shape
oldfaces = Part.Compound(before.Faces)
tool = doc.getObject("Pocket").AddSubShape
toolfaces = Part.Compound(tool.Faces)
def mid(e):
    return Part.Vertex(e.valueAt(0.5 * (e.FirstParameter + e.LastParameter)))
new = list(range(len(after.Edges)))
rim = [i for i in new if oldfaces.distToShape(mid(after.Edges[i]))[0] < 1e-6
       and toolfaces.distToShape(mid(after.Edges[i]))[0] < 1e-6]
def ctype(e):
    try:
        return e.Curve.__class__.__name__
    except Exception:
        return "undefined"
P("new edges", len(new), "rim edges", ["Edge%d" % (i + 1) for i in rim], [ctype(after.Edges[i]) for i in rim])
results = {}
for radius in (1.0, 2.0):
    out = tempfile.mktemp()
    t0 = time.time()
    pid = os.fork()
    if pid == 0:
        try:
            s = after.makeFillet(radius, [after.Edges[i] for i in rim])
            r = {"valid": s.isValid(), "solids": len(s.Solids), "vol": s.Volume}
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
        results[radius] = {"hang": True}
        P("radius", radius, "did not finish within", LIMIT, "s (child killed)")
        continue
    r = json.load(open(out)) if os.path.exists(out) else {"error": "no output (child crashed)"}
    r["seconds"] = round(time.time() - t0, 1)
    results[radius] = r
    P("radius", radius, r)
hang = [k for k, r in results.items() if r.get("hang")]
bad = [k for k, r in results.items() if r.get("error") or (not r.get("hang") and not r.get("valid"))]
if not rim:
    P("NOT_REPRODUCED (could not identify the rim edges; check the script)")
elif hang:
    P("REPRODUCED (makeFillet on the rim edges hangs for radius", hang, ")")
elif bad:
    P("REPRODUCED (no hang, but the fillet fails or is invalid for radius", bad, ")")
else:
    P("NOT_REPRODUCED (the rim fillet finishes with a valid solid)")
