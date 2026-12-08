# Issue 34609: a threaded PartDesign::Hole with a custom countersink/counterbore diameter at or below
# the clearance diameter loses the custom HoleCutDiameter/HoleCutDepth when the file is reopened.
# Build such holes, save, reopen in the same process (closeDocument + openDocument), compare the values.
import FreeCAD as App, Part, os, tempfile
V = App.Vector
cases = [("M5", "ISOMetricProfile", "Countersink", 5.0, None),
         ("M6", "ISOMetricProfile", "Counterbore", 6.2, 2.0)]
tmp = tempfile.mkdtemp()
bad = []
for size, ttype, cut, dia, depth in cases:
    doc = App.newDocument("h34609")
    body = doc.addObject("PartDesign::Body", "Body")
    box = body.newObject("PartDesign::AdditiveBox", "Box")
    box.Length = box.Width = 40; box.Height = 10
    sk = body.newObject("Sketcher::SketchObject", "Sketch")
    sk.Placement = App.Placement(V(0, 0, 10), App.Rotation())
    sk.addGeometry(Part.Circle(V(20, 20, 0), V(0, 0, 1), 2.5))
    doc.recompute()
    h = body.newObject("PartDesign::Hole", "Hole")
    h.Profile = sk
    h.Threaded = True
    h.ThreadType = ttype
    h.ThreadSize = [e for e in h.getEnumerationsOfProperty("ThreadSize") if e == size or e.startswith(size + "x")][0]
    h.HoleCutType = cut
    h.HoleCutCustomValues = True
    h.HoleCutDiameter = dia
    if depth is not None:
        h.HoleCutDepth = depth
    h.Depth = 8
    doc.recompute()
    before = (h.HoleCutDiameter.Value, h.HoleCutDepth.Value)
    fn = os.path.join(tmp, "h_%s.FCStd" % cut)
    doc.saveAs(fn)
    App.closeDocument(doc.Name)
    doc2 = App.openDocument(fn)
    h2 = doc2.getObject("Hole")
    after = (h2.HoleCutDiameter.Value, h2.HoleCutDepth.Value)
    print(size, cut, "before", before, "after open", after)
    if abs(before[0] - after[0]) > 1e-6 or abs(before[1] - after[1]) > 1e-6:
        bad.append(cut)
    App.closeDocument(doc2.Name)
if bad:
    print("REPRODUCED (custom hole-cut values reset on reopen: %s)" % ", ".join(bad))
else:
    print("NOT_REPRODUCED")
