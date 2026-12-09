# Issue 16933: Part_Section of an extruded sketch with a plane gives a wire that is "not closed".
import os
import FreeCAD, Part
doc = FreeCAD.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/b42/16933/part_section_bug.FCStd")
doc.recompute()
for o in doc.Objects: print(o.Name, o.TypeId, o.isValid(), o.getStatusString())
secs = [o for o in doc.Objects if o.TypeId == "Part::Section"]
res = []
for s in secs:
    sh = s.Shape
    print(s.Name, "edges", len(sh.Edges), "wires", len(sh.Wires), [w.isClosed() for w in sh.Wires])
    try:
        ws = Part.sortEdges(sh.Edges)
        wl = [Part.Wire(e) for e in ws]
        print("  sorted wires closed:", [w.isClosed() for w in wl])
        f = Part.Face(wl[0]); print("  face ok", f.isValid(), f.Area)
    except Exception as e:
        print("  face fail", e); wl = []
    # gaps between consecutive vertices
    import itertools
    vs = [v.Point for v in sh.Vertexes]
    gaps = []
    for e in sh.Edges:
        pass
    res.append(all(w.isClosed() for w in sh.Wires) if sh.Wires else False)
dependents = [o for o in doc.Objects if o.InList == [] and o not in secs]
bad = [o.Name for o in doc.Objects if not o.isValid()]
print("invalid objects:", bad)
if bad or not all(res):
    print("REPRODUCED: section wires closed =", res, "invalid", bad)
else:
    print("NOT_REPRODUCED")
