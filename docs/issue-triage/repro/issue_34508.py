# Issue 34508: in "Hole bug.FCStd" (a Revolution body), a PartDesign Hole (or a Pocket of a circle) with a
# long depth (25 mm) on the top flat face crashes FreeCAD; a shallow one works.
# Check: in a child FreeCADCmd, sketch a circle on the highest planar face whose normal is +/-Z, then make a
# Hole of depth 25 and a Pocket of 25 and recompute; a dead child or an invalid result is the bug.
import os, sys, subprocess

if os.environ.get("I34508_CHILD"):
    import FreeCAD, Part, Sketcher
    doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/34508/Hole bug.FCStd")
    doc.recompute()
    body = doc.getObject("Body")
    rev = doc.getObject("Revolution")
    shp = rev.Shape
    print("CHILD revolution valid", shp.isValid(), "bbox", shp.BoundBox); sys.stdout.flush()
    best = None
    for i, f in enumerate(shp.Faces):
        if f.Surface.TypeId != "Part::GeomPlane":
            continue
        n = f.normalAt(*f.Surface.parameter(f.CenterOfMass))
        if abs(abs(n.z) - 1) < 1e-6 and (best is None or f.CenterOfMass.z > best[1].CenterOfMass.z):
            best = ("Face%d" % (i + 1), f)
    if best is None:
        print("CHILD no flat top face"); print("CHILD done"); sys.stdout.flush(); os._exit(0)
    fname, face = best
    c = face.CenterOfMass
    print("CHILD top face", fname, "center", c, "area %.2f" % face.Area); sys.stdout.flush()
    results = []
    for kind in ("Hole", "Pocket"):
        sk = body.newObject("Sketcher::SketchObject", "S" + kind)
        sk.AttachmentSupport = [(rev, fname)]
        sk.MapMode = "FlatFace"
        doc.recompute()
        local = sk.getGlobalPlacement().inverse().multVec(c)
        sk.addGeometry(Part.Circle(FreeCAD.Vector(local.x, local.y, 0), FreeCAD.Vector(0, 0, 1), 2.5))
        if kind == "Hole":
            feat = body.newObject("PartDesign::Hole", "Hole")
            feat.Profile = sk
            feat.Diameter = 5
            feat.Depth = 1
            doc.recompute()
            feat.Depth = 25
        else:
            feat = body.newObject("PartDesign::Pocket", "Pocket")
            feat.Profile = sk
            feat.Length = 25
        doc.recompute()
        ok = feat.Shape.isValid() and not ("Invalid" in feat.State or "Error" in feat.State)
        print("CHILD %s depth 25: state %s valid %s volume %.2f (base %.2f)" % (kind, feat.State, feat.Shape.isValid(), feat.Shape.Volume, shp.Volume)); sys.stdout.flush()
        results.append(ok)
        body.removeObject(feat); doc.removeObject(feat.Name)
        body.removeObject(sk); doc.removeObject(sk.Name)
        doc.recompute()
    print("CHILD results", results)
    print("CHILD done"); sys.stdout.flush()
    os._exit(0)

exe = sys.executable if "FreeCAD" in os.path.basename(sys.executable) else os.environ.get("FREECADCMD", "FreeCADCmd")
r = subprocess.run([exe, os.path.abspath(__file__)], env=dict(os.environ, I34508_CHILD="1"), capture_output=True, text=True, timeout=300)
lines = [l for l in r.stdout.splitlines() if l.startswith("CHILD")]
for l in lines:
    print(l)
print("rc", r.returncode, "stderr tail:", " | ".join(r.stderr.strip().splitlines()[-3:])[:400])
if "CHILD done" not in r.stdout:
    print("REPRODUCED: the child died (rc %s)" % r.returncode)
elif any("results" in l and "False" in l for l in lines):
    print("REPRODUCED: a deep hole or pocket failed")
else:
    print("NOT_REPRODUCED: deep hole and pocket recomputed")
