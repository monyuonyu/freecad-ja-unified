# Issue 25295: a SubShapeBinder referencing another file goes stale if that file was opened and
# edited first; opening the user file does not mark the binder for recompute.
import FreeCAD as App, Part, PartDesign, tempfile, os
tmp = tempfile.mkdtemp()
src_f = os.path.join(tmp, "Source.FCStd"); usr_f = os.path.join(tmp, "User.FCStd")
src = App.newDocument("Source"); box = src.addObject("Part::Box", "Box"); src.recompute(); src.saveAs(src_f)
usr = App.newDocument("User")
usr.saveAs(usr_f)
binder = usr.addObject("PartDesign::SubShapeBinder", "Binder")
binder.Support = [(box, ("",))]
usr.recompute(); usr.save()
print("initial binder vol", binder.Shape.Volume)
App.closeDocument("User"); App.closeDocument("Source")
import time; time.sleep(1.1)  # saved stamps have 1 s resolution
# step 1: open Source first, edit it, save
src = App.openDocument(src_f)
src.Box.Length = 30; src.recompute(); src.save()
print("source box vol", src.Box.Shape.Volume)
# step 2: open the user file
usr = App.openDocument(usr_f)
b = usr.getObject("Binder")
print("binder after open: vol", b.Shape.Volume, "state", b.State, "doc touched objs", [o.Name for o in usr.Objects if "Touched" in o.State])
usr.recompute()
v = b.Shape.Volume
print("binder after usr.recompute(): vol", v)
if abs(v - src.Box.Shape.Volume) > 1e-6:
    print("REPRODUCED: binder still shows the old shape after recompute (Ctrl+R does nothing)")
else:
    print("NOT_REPRODUCED: binder follows the edited source")
