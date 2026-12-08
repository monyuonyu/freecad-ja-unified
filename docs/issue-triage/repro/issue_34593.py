# Issue 34593: changing the first Pad's Length expression ("50 - 0.5 - 20" -> "... - 30") in a body with
# a heavy MultiTransform crashes FreeCAD (std::bad_array_new_length, "Recursive calling of recompute")
# unless the body was recomputed by hand first.
# Check: in a child FreeCADCmd, open the attached file WITHOUT recomputing, change the expression,
# recompute, then change it back and recompute again; a dead child is the bug. The GUI path (task dialog
# OK) is not exercised here.
import os, sys, subprocess

if os.environ.get("I34593_CHILD"):
    import FreeCAD
    doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/34593/ralo.FCStd")
    pad = [o for o in doc.Objects if o.TypeId == "PartDesign::Pad" and any(p == "Length" for p, _ in o.ExpressionEngine)][0]
    print("CHILD pad", pad.Name, pad.ExpressionEngine); sys.stdout.flush()
    for expr in ("50 - 0.5 - 30", "50 - 0.5 - 20", "50 - 0.5"):
        pad.setExpression("Length", expr)
        n = doc.recompute()
        body = pad.getParentGeoFeatureGroup()
        bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
        print("CHILD %s recomputed %s valid=%s volume=%.1f errors=%s" % (expr, n, body.Shape.isValid(), body.Shape.Volume, bad)); sys.stdout.flush()
    print("CHILD done"); sys.stdout.flush()
    os._exit(0)

exe = sys.executable if "FreeCAD" in os.path.basename(sys.executable) else os.environ.get("FREECADCMD", "FreeCADCmd")
try:
    r = subprocess.run([exe, os.path.abspath(__file__)], env=dict(os.environ, I34593_CHILD="1"), capture_output=True, text=True, timeout=500)
except subprocess.TimeoutExpired as e:
    out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
    print("\n".join(l for l in out.splitlines() if l.startswith("CHILD")))
    print("NOT_REPRODUCED: undecided, the recompute did not finish within 500 s")
    sys.exit(0)
for l in r.stdout.splitlines():
    if l.startswith("CHILD"):
        print(l)
print("rc", r.returncode, (r.stderr.strip().splitlines() or [""])[-1][:200])
if "CHILD done" in r.stdout:
    print("NOT_REPRODUCED: the expression changes recomputed without a crash")
else:
    print("REPRODUCED: the child died (rc %s)" % r.returncode)
