# Issue 26142: Part 3D Offset (Part::Offset) on a PartDesign clone body segfaults (in OCC BRepCheck_Solid /
# BRepOffset_MakeOffset::MakeSolid), while offsetting the body's or tip's shape directly does not
# (pieterhijma, OCC 8.1 dev). Reporter's offset-crash.FCStd: clone InternalBody (Body001 or Body002) with
# PartDesign::FeatureBase the way CmdPartDesignClone does, then Part::Offset on the clone body; each in a child.
import FreeCAD as App, os, sys, subprocess
FILE = os.path.join(os.environ.get("TRIAGE_DL", ""), "26142", "offset-crash.FCStd")
mode = os.environ.get("I26142_CHILD")
if mode:
    doc = App.openDocument(FILE); doc.recompute()
    src = [o for o in doc.Objects if o.TypeId == "PartDesign::Body" and o.Label == "InternalBody"]
    src = src[0] if src else [o for o in doc.Objects if o.TypeId == "PartDesign::Body"][-1]
    body = doc.addObject("PartDesign::Body", "Body")   # as CmdPartDesignClone does
    clone = doc.addObject("PartDesign::FeatureBase", "Clone")
    body.Group = [clone]; body.Tip = clone
    clone.BaseFeature = src
    clone.Placement = src.Placement
    doc.recompute()
    target = {"clonebody": body, "clone": clone, "src": src}[mode]
    off = doc.addObject("Part::Offset", "Offset")
    off.Source = target; off.Value = 1.0; off.Mode = "Skin"; off.Join = "Arc"; off.Fill = False
    doc.recompute()
    sys.stdout.write("CHILD %s src=%s offset_valid=%s vol=%.1f state=%s\n" % (mode, src.Label, (not off.Shape.isNull()) and off.Shape.isValid(),
                     off.Shape.Volume if not off.Shape.isNull() else -1, off.State)); sys.stdout.flush()
    os._exit(0)
exe = os.path.join(App.getHomePath(), "bin", "FreeCADCmd")
crash = []
for m in ("src", "clone", "clonebody"):
    r = subprocess.run([exe, os.path.abspath(__file__)], env=dict(os.environ, I26142_CHILD=m), capture_output=True, text=True, timeout=180)
    line = [l for l in r.stdout.splitlines() if l.startswith("CHILD")]
    print("offset of", m, "rc", r.returncode, line[0] if line else "NO RESULT")
    if not line: crash.append(m)
print(("REPRODUCED: crash offsetting %s" % crash) if crash else "NOT_REPRODUCED: offset of the body, the clone and the clone body does not crash")
