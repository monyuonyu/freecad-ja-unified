# Issue 24901: VarSet formulas do not follow in LinearPattern. In the reporter's file the VarSet "Dimentions_globale"
# computes Base_Nombre_lames_inclinees = floor((Longueur - Base_Hauteur)/Base_Entre_mailles_inclinees) and the
# LinearPattern's Occurrences is bound to it. Changes Longueur, recomputes once and checks the VarSet value, the
# pattern's Occurrences and the number of solids/volume all follow.
import FreeCAD as App, os, math
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "24901", "Callebotis45.FCStd"))
doc.recompute()
vs = [o for o in doc.Objects if o.TypeId == "App::VarSet" and hasattr(o, "Longueur")][0]
ct = [o for o in doc.Objects if o.TypeId == "App::VarSet" and o is not vs][0]
lp = doc.getObject("LinearPattern")
def show(tag):
    exp = math.floor((vs.Longueur.Value - ct.Base_Hauteur.Value) / ct.Base_Entre_mailles_inclinees.Value)
    print(tag, "Longueur", vs.Longueur, "var", vs.Base_Nombre_lames_inclinees, "expected", exp, "LP.Occurrences", lp.Occurrences,
          "LP vol %.0f" % lp.Shape.Volume, "states", vs.State, lp.State, flush=True)
    return exp
show("start")
bad = []
for L in (500.0, 1500.0, 1000.0):
    vs.Longueur = L
    doc.recompute()
    exp = show("L=%g" % L)
    if vs.Base_Nombre_lames_inclinees != exp or lp.Occurrences != exp or "Touched" in lp.State or "Touched" in vs.State:
        bad.append(L)
print("REPRODUCED (pattern did not follow for Longueur %s)" % bad if bad else "NOT_REPRODUCED (VarSet formula and LinearPattern Occurrences follow after one recompute)")
