# Issue 17962 (PR 29494): the C++ DXF exporter (Import.writeDXFObject, the default when
# "Use legacy Python exporter" is off) ignores a sketch's Placement: SketchExportHelper::getFlatSketchXY
# projects the sketch onto its own plane at its own origin, so a sketch moved by Placement lands at 0,0.
# Check: a sketch with a circle at (0,0) r=5 and Placement x=50, y=20; export; read the CIRCLE centre
# (group codes 10/20) back from the DXF text.
import FreeCAD, Part, Import, os, tempfile

doc = FreeCAD.newDocument("repro")
sk = doc.addObject("Sketcher::SketchObject", "Sketch")
sk.addGeometry(Part.Circle(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 5))
sk.Placement = FreeCAD.Placement(FreeCAD.Vector(50, 20, 0), FreeCAD.Rotation())
doc.recompute()
path = os.path.join(tempfile.mkdtemp(), "out.dxf")
Import.writeDXFObject([sk], path)
lines = [l.strip() for l in open(path, errors="replace").read().splitlines()]
centres = []
for i, l in enumerate(lines):
    if l == "CIRCLE" and lines[i - 1] == "0":
        j = i + 1; c = {}
        while j + 1 < len(lines) and lines[j] != "0":
            if lines[j] in ("10", "20"):
                c[lines[j]] = float(lines[j + 1])
            j += 2
        centres.append((c.get("10"), c.get("20")))
print("CIRCLE centres:", centres)
if not centres:
    print("ERROR: no CIRCLE in output")
elif all(abs(x - 50) < 1e-6 and abs(y - 20) < 1e-6 for x, y in centres):
    print("NOT_REPRODUCED: circle written at the sketch placement (50, 20)")
else:
    print("REPRODUCED: circle written at", centres, "instead of (50, 20)")
