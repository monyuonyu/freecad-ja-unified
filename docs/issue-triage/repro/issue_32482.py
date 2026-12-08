# Issue 32482: a failed Document.saveAs() must not change the document.
# Save a new document to a path that cannot be written (a file inside /dev/null) and check whether
# FileName / Label / Uid changed although the save failed.
import FreeCAD

doc = FreeCAD.newDocument("Unnamed")
doc.addObject("Part::Box", "Box")
doc.recompute()
before = (doc.FileName, doc.Label, str(doc.Uid))
err = ""
try:
    ok = doc.saveAs("/dev/null/cannot_write_here.FCStd")
    err = "returned %r" % (ok,)
except Exception as e:
    err = "%s: %s" % (type(e).__name__, e)
after = (doc.FileName, doc.Label, str(doc.Uid))
print("saveAs:", err)
print("before:", before)
print("after: ", after)
changed = [n for n, a, b in zip(("FileName", "Label", "Uid"), before, after) if a != b]
# a following plain save() should not silently target the bad path either
try:
    doc.save()
    second = "save() ok"
except Exception as e:
    second = "save() -> %s: %s" % (type(e).__name__, e)
print(second)
if changed:
    print("REPRODUCED (failed saveAs changed %s)" % ", ".join(changed))
else:
    print("NOT_REPRODUCED")
