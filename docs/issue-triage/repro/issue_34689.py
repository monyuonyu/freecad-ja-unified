# Issue 34689 (PR 34716): a UTF-8 character split between two 48 KiB reads of Document.xml is
# loaded as "??" (StdInputStream::readBytes checks every chunk on its own). Saves Japanese labels
# long enough to cross several read boundaries, reopens, and compares them.
import os, tempfile
import FreeCAD as App
d = tempfile.mkdtemp()
path = os.path.join(d, "utf8split.FCStd")
doc = App.newDocument("Utf8Split")
want = {}
for i in range(12):
    o = doc.addObject("App::FeaturePython", "Obj%d" % i)
    o.addProperty("App::PropertyString", "Note")
    o.Note = "x" * i + "日本語の説明文" * 3000   # 3 bytes a character, ~63 KB each
    want[o.Name] = o.Note
doc.saveAs(path)
App.closeDocument(doc.Name)
doc = App.openDocument(path)
bad = [n for n, v in want.items() if doc.getObject(n).Note != v]
qs = sum(doc.getObject(n).Note.count("?") for n in want)
if bad:
    print("REPRODUCED: %d of %d strings changed after reopening, %d '?' in them" % (len(bad), len(want), qs))
else:
    print("NOT_REPRODUCED: all %d strings came back unchanged" % len(want))
