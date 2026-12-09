# Issue 34484: SVG import fails as a whole when an <ellipse> has no rx or ry (importSVG.py reads
# data["rx"] / data["ry"] without a default). SVG 1.1 says skip the element, SVG 2 says "auto" (use
# the other radius). Imports a file with a rect, an ellipse without ry and one without rx/ry.
import FreeCAD as App, os, tempfile
import importSVG
svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100">'
       '<rect x="10" y="10" width="20" height="20" fill="none" stroke="black"/>'
       '<ellipse cx="50" cy="50" rx="10" fill="none" stroke="black"/>'
       '<ellipse cx="70" cy="70" fill="none" stroke="black"/>'
       '</svg>')
path = os.path.join(tempfile.mkdtemp(), "t.svg")
open(path, "w").write(svg)
doc = App.newDocument("S")
err = None
try:
    importSVG.insert(path, doc.Name)
except Exception as e:
    err = "%s: %s" % (type(e).__name__, e)
names = [o.Name for o in doc.Objects]
print("error", err, "objects", names)
if err or not any(n.startswith("Rectangle") or n.startswith("Face") or n.startswith("Path") for n in names) and len(names) < 1:
    print("REPRODUCED: the SVG import stopped on an ellipse without rx/ry:", err)
else:
    print("NOT_REPRODUCED: the import went on, objects", names)
