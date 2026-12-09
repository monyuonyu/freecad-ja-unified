# Issue 34109: a link array element changed with Link Copy On Change is ignored by Part's shape of the
# array (Extrude, Union, ... get the original shape for every element).
# CLI. A 3-element link array of a 10 mm box (Length marked CopyOnChange); element 1 gets
# LinkCopyOnChange=Enabled and Length=20, which makes it link to a copy. Part.getShape(array) must then
# hold one 2000 mm^3 solid.
import FreeCAD as App, Part, os, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
doc = App.newDocument("T34109")
small = doc.addObject("Part::Box", "Small")
small.setPropertyStatus("Length", "CopyOnChange")
arr = doc.addObject("App::Link", "Array")
arr.LinkedObject = small
arr.ElementCount = 3
arr.ShowElement = True
doc.recompute()
e = arr.ElementList[1]
e.LinkCopyOnChange = "Enabled"
doc.recompute()
e.Length = 20
doc.recompute()
vols = sorted(round(s.Volume) for s in Part.getShape(arr).Solids)
P("element links to", e.LinkedObject.Name, "| element shape volume", round(Part.getShape(e).Volume), "| array solid volumes", vols)
if 2000 not in vols:
    P("REPRODUCED: the array's shape ignores the element's copy")
else:
    P("NOT_REPRODUCED: the array's shape uses the element's copy")
os._exit(0)
