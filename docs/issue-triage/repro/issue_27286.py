# Issue 27286: PartDesign body whose last feature is a PolarPattern exports an empty/tiny STL/3MF.
# Opens the reporter's file, recomputes, and for each Body checks the tip shape (valid, volume) and the
# triangle count of an STL and 3MF export of the Body read back with Mesh.
import FreeCAD as App, Mesh, os, sys, tempfile
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "27286", "tape holder.FCStd"))
doc.recompute()
bad = []
tmp = tempfile.mkdtemp()
for body in [o for o in doc.Objects if o.TypeId == "PartDesign::Body"]:
    tip = body.Tip
    sh = body.Shape
    if sh.isNull():
        print(body.Name, "empty body (no tip)", flush=True); continue
    print(body.Name, "tip", tip.Name if tip else None, "state", tip.State if tip else None,
          "valid", sh.isValid(), "solids", len(sh.Solids), "vol %.1f" % sh.Volume, flush=True)
    for ext in ("stl", "3mf"):
        p = os.path.join(tmp, body.Name + "." + ext)
        try:
            Mesh.export([body], p)
            m = Mesh.Mesh(p)
            n = m.CountFacets
            print("  %s size %d facets %d" % (ext, os.path.getsize(p), n), flush=True)
            if n == 0 and sh.Volume > 0:
                bad.append("%s %s" % (body.Name, ext))
        except Exception as e:
            print("  %s export error %r" % (ext, e)); bad.append("%s %s error" % (body.Name, ext))
print("REPRODUCED (empty export: %s)" % ", ".join(bad) if bad else "NOT_REPRODUCED (every body exports facets)")
