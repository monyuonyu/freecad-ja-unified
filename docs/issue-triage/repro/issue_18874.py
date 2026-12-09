# Issue 18874: Pocket "UpToFace" on a cylindrical face goes through all instead of stopping,
# when the profile extends past the cylinder (threshold on the transversal circle diameter).
import FreeCAD as App, shutil, tempfile, os
src = os.environ.get("TRIAGE_PILOT", ".") + "/dl/b30_18874/ToFace_Bug.FCStd"
t = tempfile.mkdtemp(); f = os.path.join(t, "t.FCStd"); shutil.copy(src, f)
d = App.openDocument(f)
sk = d.getObject("Sketch002"); pk = d.getObject("Pocket001")
circ = [i for i, g in enumerate(sk.Geometry) if "Circle" in type(g).__name__]
cons = [(i, c) for i, c in enumerate(sk.Constraints) if c.Type in ("Diameter", "Radius")]
print("circles", circ, "dim constraints", [(i, c.Type, c.Value) for i, c in cons])
def run(diam):
    i, c = cons[0]
    # the diameter is driven by an expression in the file, so change the expression
    sk.setExpression("Constraints[%d]" % i, "%.4f mm" % (diam if c.Type == "Diameter" else diam / 2))
    pk.Type = "UpToFace"; d.recompute()
    v_up = pk.Shape.Volume; ok = pk.isValid()
    pk.Type = "ThroughAll"; pk.Reversed = True; d.recompute(); v_all = pk.Shape.Volume; pk.Reversed = False
    pk.Type = "UpToFace"; d.recompute()
    return v_up, v_all, ok
res = {}
for dia in (4.6135, 4.6136, 4.8):
    v_up, v_all, ok = run(dia)
    res[dia] = (v_up, v_all)
    print("  radius now", sk.Geometry[circ[0]].Radius)
    print("diameter %.4f: UpToFace V=%.4f  ThroughAll V=%.4f  valid=%s  -> %s" % (dia, v_up, v_all, ok, "same as through all" if abs(v_up - v_all) < 1e-6 else "stops"))
jump = res[4.6135][0] - res[4.6136][0]
print("removed-volume jump between d=4.6135 and d=4.6136: %.4f mm3 (a continuous cut changes by ~0.001)" % jump)
if abs(jump) > 0.1 or any(abs(a - b) < 1e-6 for a, b in res.values()):
    print("REPRODUCED: UpToFace result jumps at the diameter threshold (cuts past the cylinder face)")
else:
    print("NOT_REPRODUCED: UpToFace changes continuously and stops at the cylinder")
