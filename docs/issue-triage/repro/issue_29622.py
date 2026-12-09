# Issue 29622: a PartDesign loft (3 sketches) + Mirrored; after toggling "Ruled" and "Closed"
# on and off the model looks broken. The reporter's saved file has the loft solid with a
# negative volume (inside-out solid). This recomputes the reporter's file, then toggles
# Ruled/Closed on and off again and checks the sign of the loft volume each time.
# Attachment: $TRIAGE_DL/29622/loft_mirror_bug.FCStd (from loft_mirror_bug.zip).
import os
import FreeCAD as App
d = App.openDocument(os.environ["TRIAGE_DL"] + "/29622/loft_mirror_bug.FCStd")
loft = d.getObject("AdditiveLoft"); mir = d.getObject("Mirrored")
def state(tag):
    v = loft.Shape.Volume; m = mir.Shape.Volume
    print("%-28s loft vol %.3f valid %s | mirrored vol %.3f valid %s" % (tag, v, loft.Shape.isValid(), m, mir.Shape.isValid()))
    return v
vols = [state("as saved")]
loft.touch(); d.recompute(); vols.append(state("recomputed"))
for prop in ("Closed", "Ruled", "Closed"):
    setattr(loft, prop, True); d.recompute(); state("%s on" % prop)
    setattr(loft, prop, False); d.recompute(); vols.append(state("%s off again" % prop))
print("loft sections:", [s.Name for s in [loft.Profile[0]] + [x[0] for x in loft.Sections]])
if any(v < 0 for v in vols[1:]):
    print("REPRODUCED: after recompute the loft solid has a negative volume (inside-out) %s" % ["%.1f" % v for v in vols])
else:
    print("NOT_REPRODUCED: the loft volume is positive after recompute and toggling %s" % ["%.1f" % v for v in vols])
