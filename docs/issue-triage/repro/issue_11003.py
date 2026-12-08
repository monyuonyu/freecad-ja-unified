# Issue 11003: PartDesign Boolean (Fuse) of Body A with Body B, where B holds a SubShapeBinder of an
# (the DAG message only goes to the report view; the script checks the side effect: Boolean still touched)
# edge of A, reports "The graph must be a DAG"
import FreeCAD, Part
doc = FreeCAD.newDocument("d")
A = doc.addObject("PartDesign::Body", "partA")
boxA = doc.addObject("PartDesign::AdditiveBox", "BoxA"); A.addObject(boxA)
B = doc.addObject("PartDesign::Body", "partB")
boxB = doc.addObject("PartDesign::AdditiveBox", "BoxB"); B.addObject(boxB)
boxB.Placement.Base = FreeCAD.Vector(5, 5, 5)
doc.recompute()
sb = doc.addObject("PartDesign::SubShapeBinder", "Binder"); B.addObject(sb)
sb.Support = [(A, ("Edge1",))]
doc.recompute()

bo = doc.addObject("PartDesign::Boolean", "Boolean"); A.addObject(bo)
bo.Type = "Fuse"
err = None
try:
    bo.addObjects([B])
except Exception as e:
    err = "addObjects: %s" % e
try:
    r = doc.recompute()
    print("recompute returned", r)
except Exception as e:
    err = "recompute: %s" % e
print("err", err)
for o in doc.Objects:
    if not o.isValid():
        print("invalid", o.Name, o.getStatusString())
print("Boolean State", bo.State)
bad = (err and "DAG" in err) or ("Touched" in bo.State) or any("DAG" in o.getStatusString() for o in doc.Objects)
print("Boolean valid", bo.isValid(), "volume", bo.Shape.Volume if not bo.Shape.isNull() else None)
print("REPRODUCED (\"The graph must be a DAG\" and the Boolean stays touched after recompute)" if bad else "NOT_REPRODUCED")
