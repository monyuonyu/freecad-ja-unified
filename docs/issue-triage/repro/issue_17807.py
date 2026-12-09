# Issue 17807: STEP import with "merge compound" off drops wireframe edges (GEOMETRIC_CURVE_SET).
import os
import FreeCAD, Part, Import
D = os.environ.get("TRIAGE_PILOT", ".") + "/dl/b42/17807/"
def free_edges(shape):
    return len(shape.Edges) - len(Part.Compound(shape.Faces).Edges) if shape.Faces else len(shape.Edges)
bad = []
for fn in ("Composite-obj-Composite.step", "Composite-obj-CompositeCircle.step"):
    ref = Part.read(D + fn)
    print(fn, "Part.read: edges", len(ref.Edges), "free edges", free_edges(ref), "solids", len(ref.Solids))
    for merge, ulg in ((True, False), (False, False), (False, True)):
        for mode in (0,):
            doc = FreeCAD.newDocument("d")
            try:
                Import.insert(D + fn, doc.Name, merge=merge, useLinkGroup=ulg, mode=mode)
            except Exception as e:
                print("  exception", e)
            doc.recompute()
            shapes = [o.Shape for o in doc.Objects if hasattr(o, "Shape") and o.TypeId.startswith("Part::") and not o.Shape.isNull()]
            # count free edges across leaf Part::Feature objects only
            leaves = [o for o in doc.Objects if o.TypeId == "Part::Feature"]
            fe = sum(free_edges(o.Shape) for o in leaves)
            so = sum(len(o.Shape.Solids) for o in leaves)
            print("  useLinkGroup=%s merge=%s mode=%d objects=%d leafFeatures=%d freeEdges=%d solids=%d" % (ulg, merge, mode, len(doc.Objects), len(leaves), fe, so))
            if fe < free_edges(ref):
                bad.append((fn, 'merge=%s' % merge, 'useLinkGroup=%s' % ulg, fe))
            FreeCAD.closeDocument(doc.Name)
if bad:
    print("REPRODUCED: free edges missing in", bad)
else:
    print("NOT_REPRODUCED")
