# Issue 19600: getParent() result depends on InList order after moving a group out and back
import os
import FreeCAD as App, sys
path=sys.argv[-1] if sys.argv[-1].endswith('.FCStd') else os.environ.get("TRIAGE_PILOT", ".") + '/b3_2/dl/19600/closeGroupWires_bug.FCStd'
doc=App.openDocument(path)
w=doc.getObject("Wire006")
def show(o): return None if o is None else o.Name
p1=w.getParent()
print("before:", show(p1), [o.Name for o in w.InList])
grp=[o for o in w.InList if o.isDerivedFrom("App::DocumentObjectGroup")]
print("direct groups:", [g.Name for g in grp])
g=grp[0]
part=g.getParentGeoFeatureGroup() or [o for o in g.InList if o.TypeId=="App::Part"][0]
print("group", g.Name, "in part", part.Name)
# step 4: drag group out of the Part to document root
part.removeObject(g)
doc.recompute()
# step 5: drop it back into the Part
part.addObject(g)
doc.recompute()
p2=w.getParent()
print("after:", show(p2), [o.Name for o in w.InList])
if show(p1)!=show(p2):
    print("REPRODUCED: getParent changed from %s to %s after moving the group out and back"%(show(p1),show(p2)))
else:
    print("NOT_REPRODUCED: getParent stays %s"%show(p1))
