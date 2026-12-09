# Issue 33761: an App::Link with LinkCopyOnChange = Tracking and its own spreadsheet Configuration
# ("large") falls back to the master's configuration ("medium") after the source is changed.
# Copies the reporter's two files to a temp dir, changes the master Box Width 20 -> 25, recomputes
# and saves the master, recomputes the variant and checks that the copied Box is 200 x 25 x 100.
import os, shutil, tempfile
import FreeCAD as App

src = os.path.join(os.environ["TRIAGE_DL"], "33761")
tmp = tempfile.mkdtemp()
for f in ("configuration_dependency_test.FCStd", "configuration_dependency_variant.FCStd"):
    shutil.copy(os.path.join(src, f), tmp)
master = App.openDocument(os.path.join(tmp, "configuration_dependency_test.FCStd"))
variant = App.openDocument(os.path.join(tmp, "configuration_dependency_variant.FCStd"))
master.recompute(); variant.recompute()
box = master.getObject("Box")
link = variant.getObject("Link")
def vb():
    # the copy is re-made on recompute (new names), so look the Box up each time
    boxes = [o for o in variant.Objects if o.TypeId == "Part::Box"]
    return boxes[-1]
def dims(b):
    return (round(b.Length.Value, 3), round(b.Width.Value, 3), round(b.Height.Value, 3))
print("before: master", dims(box), "variant", dims(vb()), [o.Name for o in variant.Objects if o.TypeId == "Part::Box"], "variant Configuration", link.Configuration)
box.Width = 25
master.recompute()
master.save()
variant.recompute()
sheets = [o for o in variant.Objects if o.TypeId == "Spreadsheet::Sheet"]
sheet = sheets[-1]
print("after:  master", dims(box), "variant", dims(vb()), "variant Configuration", link.Configuration,
      "variant sheet state", sheet.State)
got = dims(vb())
if got != (200.0, 25.0, 100.0):
    print("REPRODUCED variant is", got, "instead of (200, 25, 100) with Configuration", link.Configuration)
else:
    print("NOT_REPRODUCED variant keeps its configuration:", got)
shutil.rmtree(tmp, ignore_errors=True)
