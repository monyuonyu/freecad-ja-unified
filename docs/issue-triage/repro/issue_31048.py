# Issue 31048: a PartDesign Chamfer larger than the pad allows produces broken geometry instead of an
# error. Opens the reporter's ChamferBroken.FCStd, recomputes, and checks whether the Chamfer ends with a
# valid solid smaller than the Pad (or with an error state) -- an invalid/odd shape without error = REPRODUCED.
import FreeCAD as App, os, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "31048", "ChamferBroken.FCStd"))
doc.recompute()
pad, ch = doc.getObject("Pad"), doc.getObject("Chamfer")
P("chamfer size", ch.Size, "edges", ch.Base[1] if ch.Base else None)
P("pad   valid", pad.Shape.isValid(), "vol %.3f" % pad.Shape.Volume)
st = ch.State
s = ch.Shape
P("chamfer state", st, "valid", s.isValid(), "solids", len(s.Solids), "vol %.3f" % s.Volume)
bad = ("Invalid" not in st and "Error" not in st) and (not s.isValid() or s.Volume >= pad.Shape.Volume - 1e-6 or len(s.Solids) != 1)
P(("REPRODUCED (no error, chamfer shape valid=%s vol=%.3f vs pad %.3f)" if bad else "NOT_REPRODUCED (state=%s valid=%s vol=%.3f vs pad %.3f)") % ((s.isValid(), s.Volume, pad.Shape.Volume) if bad else (st, s.isValid(), s.Volume, pad.Shape.Volume)))
