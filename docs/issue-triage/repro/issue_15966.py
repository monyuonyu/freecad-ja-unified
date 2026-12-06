# Issue 15966: FreeCAD.closeDocument(name) fails when name contains '-'
import FreeCAD, tempfile, os
d = tempfile.mkdtemp()
ok = True
for name in ["something", "some_thing", "some-thing"]:
    doc = FreeCAD.newDocument(name)
    print("requested", name, "-> internal Name", doc.Name)
    doc.saveAs(os.path.join(d, name + ".FCStd"))
    try:
        FreeCAD.closeDocument(name)
        print("closed", name)
    except Exception as e:
        print("closeDocument(%r) failed: %r" % (name, e))
        ok = False
        FreeCAD.closeDocument(doc.Name)
print("NOT_REPRODUCED" if ok else "REPRODUCED (closeDocument rejects the name given to newDocument because it was sanitized)")
