# Issue 18980: STEP export through Import.export comes out scaled by 1000 after gmsh ran in the same
# process. gmsh's Geometry.OCCTargetUnit=M sets the OCCT static "xstep.cascade.unit" to M, and the
# export document does not carry its own length unit. Check: export a 10 mm box with Import.export
# before and after Part.setStaticValue("xstep.cascade.unit", "M") (what gmsh does), compare the
# largest coordinate written to the file.
import os, re, tempfile, FreeCAD, Part, Import
doc = FreeCAD.newDocument("t18980")
b = doc.addObject("Part::Box", "Box"); b.Length = 10; b.Width = 10; b.Height = 10
doc.recompute()
tmp = tempfile.mkdtemp()
def maxcoord(path):
    txt = open(path, errors="replace").read()
    m = 0.0
    for c in re.findall(r"CARTESIAN_POINT\('[^']*',\(([^)]*)\)", txt):
        for v in c.split(","):
            try: m = max(m, abs(float(v)))
            except ValueError: pass
    unit = re.findall(r"SI_UNIT\(([^)]*)\.METRE\.\)", txt)
    return m, unit
p1 = os.path.join(tmp, "a.step"); Import.export([b], p1)
m1 = maxcoord(p1)
Part.setStaticValue("xstep.cascade.unit", "M")
p2 = os.path.join(tmp, "b.step"); Import.export([b], p2)
m2 = maxcoord(p2)
print("before:", m1, "after cascade.unit=M:", m2)
ok = abs(m1[0] - 10) < 1e-6 and abs(m2[0] - 10) < 1e-6 and m1[1] == m2[1]
if not ok:
    print("REPRODUCED: the written box changes when xstep.cascade.unit is M (%s -> %s)" % (m1, m2))
else:
    print("NOT_REPRODUCED: the box is written as 10 mm both times")
