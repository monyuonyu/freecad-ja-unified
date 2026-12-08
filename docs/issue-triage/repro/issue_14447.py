# Issue 14447: a Part Revolve of an arc of ellipse (major axis on X, sketch on XZ) exports to STEP as broken geometry
# (reimported solid looks like the dome fused with its mirror, and import is slow)
import FreeCAD as App, Import, os, tempfile, time
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "14447", "Ellipse.FCStd"))
doc.recompute()
o = doc.getObject("Revolve")
sh = o.Shape
p = os.path.join(tempfile.mkdtemp(), "e.step")
Import.export([o], p)
t = time.time()
d2 = App.newDocument("re")
Import.insert(p, d2.Name)
dt = time.time() - t
s2 = [x for x in d2.Objects if hasattr(x, "Shape") and not x.Shape.isNull()][0].Shape
bb1, bb2 = sh.BoundBox, s2.BoundBox
print("orig  valid", sh.isValid(), "vol %.3f" % sh.Volume, "bbox z %.3f..%.3f" % (bb1.ZMin, bb1.ZMax), "faces", [type(f.Surface).__name__ for f in sh.Faces])
print("step  valid", s2.isValid(), "vol %.3f" % s2.Volume, "bbox z %.3f..%.3f" % (bb2.ZMin, bb2.ZMax), "faces", [type(f.Surface).__name__ for f in s2.Faces], "import %.1fs" % dt)
ok = s2.isValid() and abs(sh.Volume - s2.Volume) < 1e-3 * abs(sh.Volume) and abs(bb1.ZMin - bb2.ZMin) < 1e-3 and abs(bb1.ZMax - bb2.ZMax) < 1e-3
print("NOT_REPRODUCED (round trip keeps volume and bbox)" if ok else "REPRODUCED (STEP round trip changes the revolved ellipse solid)")
