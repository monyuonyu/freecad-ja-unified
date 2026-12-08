# Issue 16935: SVG geometry import leaves a closed path (ends with "z", relative moves) slightly open.
# Imports the reporter's minimal and original SVGs (TRIAGE_DL/16935/*.svg) and checks every wire is closed / has a face.
import FreeCAD as App, os, glob, importSVG
bad = []
for f in sorted(glob.glob(os.path.join(os.environ["TRIAGE_DL"], "16935", "*.svg"))):
    doc = App.newDocument("S")
    importSVG.insert(f, doc.Name)
    doc.recompute()
    for o in doc.Objects:
        if hasattr(o, "Shape") and not o.Shape.isNull():
            info = (os.path.basename(f), o.Label, len(o.Shape.Faces), [w.isClosed() for w in o.Shape.Wires])
            print(info)
            if not o.Shape.Faces or not all(w.isClosed() for w in o.Shape.Wires):
                bad.append(info)
    App.closeDocument(doc.Name)
print("REPRODUCED %r" % bad if bad else "NOT_REPRODUCED")
