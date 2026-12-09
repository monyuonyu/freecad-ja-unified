# Issue 19383: fillet/chamfer on the edges of a pocket that touches the flat top of a dome
# (revolve or filleted cylinder) gives a broken result. Recompute the three attached files and
# check every Fillet/Chamfer: error state, shape validity, and whether the volume changed sensibly.
import FreeCAD as App, os
bad = []
for name in ("filletbug0.fcstd", "filletbug1.fcstd", "filletbug2.fcstd"):
    doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "19383", name))
    doc.recompute()
    for o in doc.Objects:
        if o.TypeId in ("PartDesign::Fillet", "PartDesign::Chamfer"):
            s = o.Shape
            base = o.BaseFeature.Shape if o.BaseFeature else None
            st = o.State
            valid = (not s.isNull()) and s.isValid()
            nsol = len(s.Solids) if not s.isNull() else 0
            dv = (s.Volume - base.Volume) if (valid and base and not base.isNull()) else None
            chk = ""
            if valid:
                try:
                    s.check(True)
                except Exception as e:
                    chk = str(e)[:120].replace("\n", " ")
                    valid = False
            print(name, o.Name, o.TypeId, "state", st, "valid", valid, "solids", nsol, "dV", dv, chk)
            if "Invalid" in st or not valid or nsol != 1 or (dv is not None and dv > 1e-6):
                bad.append((name, o.Name))
    App.closeDocument(doc.Name)
print("REPRODUCED %s" % bad if bad else "NOT_REPRODUCED (all fillets/chamfers valid, one solid, material removed)")
