# Issue 33844: a Pad on a body whose BaseFeature is a solid made from an STL mesh removes most of the
# BaseFeature when padded towards it (the other direction is fine). Opens the reporter's file, recomputes
# the Pad both ways and checks that the result still contains the whole BaseFeature (base minus result ~ 0).
import os
import FreeCAD as App

path = os.path.join(os.environ["TRIAGE_DL"], "33844", "test 2 ryobi bitholder v27.1.FCStd")
doc = App.openDocument(path)
base = doc.getObject("BaseFeature")
pad = doc.getObject("Pad")
doc.recompute()
bs = base.Shape
print("base valid", bs.isValid(), "solids", len(bs.Solids), "faces", len(bs.Faces), "volume", round(bs.Volume, 3))
bad = []
for rev in (False, True):
    pad.Reversed = rev
    doc.recompute()
    s = pad.Shape
    try:
        lost = bs.cut(s).Volume
    except Exception as e:
        lost = "error: %s" % e
    print("Reversed", rev, "state", pad.State, "valid", s.isValid(), "solids", len(s.Solids),
          "volume", round(s.Volume, 3), "base volume lost", lost if isinstance(lost, str) else round(lost, 3))
    if pad.State and "Invalid" in pad.State or isinstance(lost, str) or lost > 0.01 * bs.Volume or s.Volume < bs.Volume:
        bad.append(rev)
print(("REPRODUCED pad loses the BaseFeature for Reversed=%s" % bad) if bad else "NOT_REPRODUCED")
