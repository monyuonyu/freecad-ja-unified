# Issue 29139: in "roller for eggs.FCStd", changing Sketch002's AttachmentOffset (x=1, y=0, then angle 30 deg)
# crashes FreeCAD, but only if the file was not recomputed first (BSpline "Weight too small" warnings follow).
# Check: in a child FreeCADCmd, open WITHOUT recompute, change the offset in the reported order and
# recompute after each step; a dead child is the bug.
import os, sys, subprocess

if os.environ.get("I29139_CHILD"):
    import FreeCAD
    doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/29139/roller for eggs.FCStd")
    s = doc.getObject("Sketch002")
    print("CHILD offset before", s.AttachmentOffset, "support", s.AttachmentSupport, s.MapMode); sys.stdout.flush()
    pl = s.AttachmentOffset
    steps = [("y=0", FreeCAD.Vector(pl.Base.x, 0, pl.Base.z), pl.Rotation),
             ("x=1", FreeCAD.Vector(1, 0, pl.Base.z), pl.Rotation),
             ("angle 30", FreeCAD.Vector(1, 0, pl.Base.z), FreeCAD.Rotation(pl.Rotation.Axis, 30))]
    for name, base, rot in steps:
        s.AttachmentOffset = FreeCAD.Placement(base, rot)
        doc.recompute()
        bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
        print("CHILD %s recomputed, errors %s" % (name, bad)); sys.stdout.flush()
    print("CHILD done"); sys.stdout.flush()
    os._exit(0)

exe = sys.executable if "FreeCAD" in os.path.basename(sys.executable) else os.environ.get("FREECADCMD", "FreeCADCmd")
import tempfile
log = tempfile.NamedTemporaryFile("w+", suffix=".log", delete=False)
try:
    r = subprocess.run([exe, os.path.abspath(__file__)], env=dict(os.environ, I29139_CHILD="1"), stdout=log, stderr=subprocess.PIPE, text=True, timeout=400)
except subprocess.TimeoutExpired:
    print("\n".join(l for l in open(log.name).read().splitlines() if l.startswith("CHILD")))
    # the y=0 and x=1 steps take seconds; a step that does not finish in 400 s is a hang, not slowness
    print("REPRODUCED: the child hung (no result within 400 s), no crash but the recompute never ends")
    sys.exit(0)
r.stdout = open(log.name).read()
for l in r.stdout.splitlines():
    if l.startswith("CHILD"):
        print(l)
print("rc", r.returncode, "stderr tail:", " | ".join(r.stderr.strip().splitlines()[-3:])[:400])
if "CHILD done" in r.stdout:
    print("NOT_REPRODUCED: offset changes recomputed without a crash")
else:
    print("REPRODUCED: the child died (rc %s)" % r.returncode)
