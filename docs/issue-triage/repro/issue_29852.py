# Issue 29852 (Roy-043's "normal link" variant): App::Link with ElementCount=4 and LinkCopyOnChange; give one element
# its own value of a CopyOnChange property, save, reopen: does the element keep its own copy/value?
import FreeCAD as App, os, tempfile
src = os.environ.get("TRIAGE_PILOT", ".") + "/data/29852/roy/drill_bit_folder_normal_link.FCStd"
d = App.openDocument(src)
def show(d, tag):
    print(tag, [(e.Name, e.LinkCopyOnChange, e.LinkedObject.Name, round(float(e.d), 3) if hasattr(e.d, "__float__") else e.d,
                 round(e.Shape.BoundBox.XLength, 3)) for e in d.Link.ElementList])
show(d, "as stored:  ")
for o in d.Objects: o.touch()
d.recompute(); show(d, "recomputed: ")
e = d.Link.ElementList[1]
e.LinkCopyOnChange = "Enabled"
e.d = float(e.d) * 2 if hasattr(e.d, "__float__") else e.d
d.recompute(); show(d, "set i1.d x2:")
out = os.path.join(tempfile.mkdtemp(), "t.FCStd"); d.saveAs(out); App.closeDocument(d.Name)
d = App.openDocument(out); show(d, "reopened:   ")
d.recompute(); show(d, "reopened+recompute:")
