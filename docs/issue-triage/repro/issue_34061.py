# Issue 34061 (PR 34090): opening a file whose Part::Box has a material that is in no library stops
# reading the document (MaterialNotFound from PropertyMaterial::Restore escapes the box's own
# property loop), so the objects after it come back empty.
# Check: save a box (material set to an unknown uuid in Document.xml) followed by a cylinder with a
# label and length, reopen, and look at the box's Length and the cylinder's restored properties.
import os, re, tempfile, zipfile, FreeCAD, Part
d = tempfile.mkdtemp()
src = os.path.join(d, "a.FCStd"); dst = os.path.join(d, "b.FCStd")
doc = FreeCAD.newDocument("m34061")
b = doc.addObject("Part::Box", "Box"); b.Length = 33
c = doc.addObject("Part::Cylinder", "Cyl"); c.Label = "AfterBox"; c.Height = 44
doc.recompute(); doc.saveAs(src); FreeCAD.closeDocument(doc.Name)
zin = zipfile.ZipFile(src); zout = zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED)
n = 0
for it in zin.infolist():
    data = zin.read(it.filename)
    if it.filename == "Document.xml":
        txt = data.decode("utf-8")
        txt, n = re.subn(r'(<PropertyMaterial[^>]*uuid=")[^"]*"', r'\g<1>00000000-dead-beef-0000-000000000000"', txt)
        data = txt.encode("utf-8")
    zout.writestr(it, data)
zout.close()
print("PropertyMaterial uuids replaced:", n)
doc = FreeCAD.openDocument(dst)
bb = doc.getObject("Box"); cc = doc.getObject("Cyl")
print("Box.Length", bb.Length.Value if bb else None, "Cyl label", cc.Label if cc else None, "Cyl.Height", cc.Height.Value if cc else None)
ok = bb and abs(bb.Length.Value - 33) < 1e-9 and cc and cc.Label == "AfterBox" and abs(cc.Height.Value - 44) < 1e-9
if n == 0:
    print("NOT_REPRODUCED: no PropertyMaterial in the file (cannot test)")
elif ok:
    print("NOT_REPRODUCED: document restored with the unknown material")
else:
    print("REPRODUCED: loading stops at the unknown material")
