# Issue 28683: a document opened from the command line by a relative path keeps a relative
# FileName; an XLink from a document saved elsewhere then resolves it against the wrong dir
# (assert "info && info->pcDoc == lValue->getDocument()" in debug builds).
# Run as:  cd work28683 && FreeCADCmd box.FCStd ../issue_28683.py   (box.FCStd made beforehand)
import FreeCAD as App, os, tempfile
box = App.getDocument("box")
print("box.FileName =", repr(box.FileName))
td = tempfile.mkdtemp()
doc = App.newDocument("Unnamed")
doc.saveAs(os.path.join(td, "Unnamed.FCStd"))
link = doc.addObject("App::Link", "Link")
try:
    link.setLink(box.Box)
    doc.recompute()
    lo = link.LinkedObject
    print("link ->", lo.Document.Name if lo else None, lo.Name if lo else None, "state", link.State)
    ok = lo is box.Box
except Exception as e:
    print("setLink raised:", e); ok = False
doc.save()
import zipfile, re
xml = zipfile.ZipFile(doc.FileName).read("Document.xml").decode()
m = re.findall(r'<XLink file="([^"]*)"', xml)
print("stored XLink file attr:", m)
target = os.path.normpath(os.path.join(os.path.dirname(doc.FileName), [x for x in m if x][0])) if any(m) else None
print("resolves to:", target, "exists:", bool(target and os.path.exists(target)))
if target and not os.path.exists(target): ok = False
rel = not os.path.isabs(box.FileName)
if rel or not ok:
    print("REPRODUCED: FileName relative=%s, link ok=%s" % (rel, ok))
else:
    print("NOT_REPRODUCED: FileName is absolute and link works")
