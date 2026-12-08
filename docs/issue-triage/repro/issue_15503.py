# Issue 15503: Part Chamfer/Fillet (and PartDesign) results ignore the base object's material.
import FreeCAD as App, Part, Materials
doc = App.newDocument("t")
box = doc.addObject("Part::Box", "Box"); doc.recompute()
mm = Materials.MaterialManager()
cu = [m for uuid, m in mm.Materials.items() if "Copper" in m.Name][0]
box.ShapeMaterial = cu; doc.recompute()
ch = doc.addObject("Part::Chamfer", "Chamfer"); ch.Base = box
ch.Edges = [(1, 1.0, 1.0)]; doc.recompute()
fi = doc.addObject("Part::Fillet", "Fillet"); fi.Base = box
fi.Edges = [(1, 1.0, 1.0)]; doc.recompute()
cut = doc.addObject("Part::Cut", "Cut"); cut.Base = box; cyl = doc.addObject("Part::Cylinder", "Cyl"); cut.Tool = cyl; doc.recompute()
res = {o.Name: o.ShapeMaterial.Name for o in (box, ch, fi, cut)}
print(res)
bad = [k for k in ("Chamfer", "Fillet", "Cut") if res[k] != res["Box"]]
print(("REPRODUCED: material not inherited by %s" % bad) if bad else "NOT_REPRODUCED: Chamfer/Fillet/Cut inherit the base material")
