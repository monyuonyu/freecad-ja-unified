# Issue 33683: AdditiveLoft between a sketch and a SubShapeBinder rotated about a shared edge
# fails with "BRep_API: command not done". Also try Part.makeLoft on the two wires directly.
import FreeCAD, Part, os
doc = FreeCAD.openDocument(os.path.join(os.environ["TRIAGE_DL"], "33683", "AdditiveLoft_failure.FCStd"))
for o in doc.Objects:
    o.touch()
doc.recompute()
lf = doc.getObject("AdditiveLoft")
print("loft state", lf.State, "valid", (not lf.Shape.isNull()) and lf.Shape.isValid())
w1 = doc.getObject("Sketch").Shape.Wires[0]
w2 = doc.getObject("Binder").Shape.Wires[0]
for solid, ruled in ((True, False), (True, True), (False, True)):
    try:
        s = Part.makeLoft([w1, w2], solid, ruled)
        print("makeLoft solid=%s ruled=%s ok valid=%s" % (solid, ruled, s.isValid()))
    except Exception as e:
        print("makeLoft solid=%s ruled=%s failed: %s" % (solid, ruled, e))
print("REPRODUCED (AdditiveLoft fails)" if "Invalid" in lf.State or lf.Shape.isNull() else "NOT_REPRODUCED")
