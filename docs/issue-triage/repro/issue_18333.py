# Issue 18333: angular seconds unit "S" does not work (S is Siemens). Check expression engine.
import FreeCAD as App
d = App.newDocument("t")
b = d.addObject("Part::Box", "B")
out = {}
for e in ["7 ° + 45 M + 1 S", "7 ° + 45 M + 1 AS", "7 ° + 45 M + 1 ″"]:
    try:
        b.setExpression("Placement.Rotation.Angle", e)
        d.recompute()
        out[e] = ("ok" if "Invalid" not in b.State else "invalid", b.Placement.Rotation.Angle * 180 / 3.141592653589793, b.State)
    except BaseException as ex:
        out[e] = ("ERR", str(ex))
    print(repr(e), "->", out[e], flush=True)
exp = 7 + 45/60 + 1/3600
s = out["7 ° + 45 M + 1 S"]
a = out["7 ° + 45 M + 1 AS"]
okS = s[0] == "ok" and abs(s[1] - exp) < 1e-6
okA = a[0] == "ok" and abs(a[1] - exp) < 1e-6
if not okS:
    print("REPRODUCED: 'S' is not arc-seconds (S is Siemens in the lexer); 'AS' works:", okA)
else:
    print("NOT_REPRODUCED")
