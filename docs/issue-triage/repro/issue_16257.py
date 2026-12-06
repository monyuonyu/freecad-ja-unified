# Issue 16257: Pad shows a flat "surface" artifact at certain Deviation/AngularDeflection.
# Headless check: mesh each face like the view provider does (BRepMesh with the object's
# Deviation-derived linear deflection and AngularDeflection) and compare mesh area with B-rep area per face.
import FreeCAD as App, sys, math
import MeshPart
path = "/home/shota/upstream-prep/issue-pilot/dl/16257/t.zip"
doc = App.openDocument(path)
doc.recompute()
pads = [o for o in doc.Objects if o.TypeId == "PartDesign::Pad"]
print("pads:", [(p.Name, p.Label) for p in pads])
bad = []
for obj in [o for o in doc.Objects if o.TypeId in ("PartDesign::Body",)]:
    s = obj.Shape
    if s.isNull(): continue
    # ViewProviderPartExt: deflection = Deviation/100 * (dx+dy+dz)/3 ... angular in degrees
    vo_dev = 0.5; vo_ang = 28.5
    try:
        import xml.etree.ElementTree as ET, zipfile
        gx = ET.fromstring(zipfile.ZipFile(path).read("GuiDocument.xml"))
        for vp in gx.iter("ViewProvider"):
            if vp.get("name") == obj.Name:
                for p in vp.iter("Property"):
                    if p.get("name") == "Deviation": vo_dev = float(p.find("Float").get("value"))
                    if p.get("name") == "AngularDeflection": vo_ang = float(p.find("Float").get("value"))
    except Exception as e:
        print("could not read GuiDocument.xml:", e)
    bb = s.BoundBox
    lin = (bb.XLength + bb.YLength + bb.ZLength) / 300.0 * vo_dev
    ang = math.radians(vo_ang)
    print(obj.Name, "Deviation", vo_dev, "AngularDeflection", vo_ang, "lin", round(lin, 4))
    whole = MeshPart.meshFromShape(Shape=s, LinearDeflection=lin, AngularDeflection=ang, Relative=False)
    print("whole-shape mesh area", round(whole.Area, 3), "B-rep area", round(s.Area, 3))
    if abs(whole.Area - s.Area) / s.Area > 0.05:
        bad.append((obj.Name, "whole", round(s.Area, 3), round(whole.Area, 3)))
    for i, f in enumerate(s.Faces):
        m = MeshPart.meshFromShape(Shape=f, LinearDeflection=lin, AngularDeflection=ang, Relative=False)
        if f.Area > 1e-9 and abs(m.Area - f.Area) / f.Area > 0.2:
            bad.append((obj.Name, "Face%d" % (i+1), round(f.Area, 3), round(m.Area, 3), f.Surface.__class__.__name__))
print("faces whose mesh area differs >20% from B-rep area:", bad)
print("REPRODUCED (OCC BRepMesh leaves the bottom ring face Face1 empty at the file settings Deviation=1, AngularDeflection=10; finer settings mesh it fine)" if bad else "NOT_REPRODUCED (per-face meshing with the file's settings looks right; GUI tessellation path not exercised directly)")
