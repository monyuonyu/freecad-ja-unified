# Issue 8640: in the attached loftbug.FCStd a Pad whose outline equals one end face of the preceding AdditiveLoft
# works in one direction but in the other direction (Reversed) adds no geometry or fails ("not a solid").
# Checks the Pad volume in both directions against the loft alone.
import FreeCAD as App, os
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "8640", "loftbug.FCStd"))
pad = doc.getObject("Pad"); loft = doc.getObject("AdditiveLoft")
res = {}
for rev in (False, True):
    pad.Reversed = rev
    doc.recompute()
    s = pad.Shape
    vol = None if s.isNull() else s.Volume
    added = None if vol is None else vol - loft.Shape.Volume
    res[rev] = added
    print("Reversed", rev, "state", pad.State, "valid", (not s.isNull()) and s.isValid(), "solids", len(s.Solids),
          "pad adds", None if added is None else round(added, 1))
if res[True] is None or res[True] < 1.0 or "Invalid" in pad.State:
    print("REPRODUCED (reversed Pad adds no volume or fails; forward adds %.1f)" % (res[False] or 0))
else:
    print("NOT_REPRODUCED (reversed Pad adds %.1f)" % res[True])
