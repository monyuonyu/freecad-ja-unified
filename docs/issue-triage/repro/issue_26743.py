# Issue 26743: PartDesign Boolean in body "Koerper001" with body "Koerper" (both have BaseFeature)
# pulls the base solid (Body002) into the Boolean group as well.
import os
import FreeCAD as App
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/files01/26743/boolean_base_feature.FCStd")
target = doc.getObject("Body005")   # Koerper001
tool = doc.getObject("Body004")     # Koerper (BaseFeature -> Body002)
b = target.newObject("PartDesign::Boolean", "Boolean")
b.addObjects([tool])                 # what TaskBooleanParameters does via setObjects/addObjects
doc.recompute()
grp = [o.Name for o in b.Group]
print("Boolean.Group:", grp, "state:", b.State)
extra = [n for n in grp if n != "Body004"]
b2 = target.newObject("PartDesign::Boolean", "Boolean2")
b2.setObjects([tool]); doc.recompute()
g2 = [o.Name for o in b2.Group]; print("Boolean2.Group (setObjects):", g2)
extra += [n for n in g2 if n != "Body004"]
if extra:
    print("REPRODUCED: Boolean also took", extra)
else:
    print("NOT_REPRODUCED: Boolean holds only Body004")
