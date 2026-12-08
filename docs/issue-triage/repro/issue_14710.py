# Issue 14710: a Part Sweep whose end face is spherical comes back from STEP export/import with the spherical
# face inverted (attached file: Sweep is wrong, Sweep001 differs only in profile orientation and is fine)
import FreeCAD as App, Import, os, tempfile
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "14710", "sweep.FCStd"))
doc.recompute()
out = os.path.join(tempfile.mkdtemp(), "s.step")
bad = []
for name in ("Sweep", "Sweep001"):
    o = doc.getObject(name)
    sh = o.Shape
    p = out.replace("s.step", name + ".step")
    Import.export([o], p)
    d2 = App.newDocument("re" + name)
    Import.insert(p, d2.Name)
    s2 = [x for x in d2.Objects if hasattr(x, "Shape") and not x.Shape.isNull()][0].Shape
    sph = [f for f in sh.Faces if "Sphere" in type(f.Surface).__name__]
    sph2 = [f for f in s2.Faces if "Sphere" in type(f.Surface).__name__]
    def nrm(fs):
        r = []
        for f in fs:
            u0, u1, v0, v1 = f.ParameterRange
            c = f.valueAt((u0 + u1) / 2, (v0 + v1) / 2)
            r.append((round(c.x, 3), round(c.y, 3), round(c.z, 3), f.normalAt((u0 + u1) / 2, (v0 + v1) / 2)))
        return r
    print(name, "orig: valid", sh.isValid(), "vol %.4f" % sh.Volume, "faces", len(sh.Faces), "sphere faces", len(sph))
    print(name, "step: valid", s2.isValid(), "vol %.4f" % s2.Volume, "faces", len(s2.Faces), "sphere faces", len(sph2))
    # compare the outward direction of the spherical face: point slightly along the normal must be outside the solid
    def outward_ok(solid, fs):
        ok = []
        for f in fs:
            u0, u1, v0, v1 = f.ParameterRange
            u, v = (u0 + u1) / 2, (v0 + v1) / 2
            n = f.normalAt(u, v)
            if f.Orientation == "Reversed":
                n = n * -1
            pt = f.valueAt(u, v) + n * 0.05
            ok.append(not solid.isInside(pt, 1e-6, True))
        return ok
    o1, o2 = outward_ok(sh, sph), outward_ok(s2, sph2)
    print(name, "sphere face outward normal ok: orig", o1, "step", o2)
    same = abs(sh.Volume - s2.Volume) < 1e-3 * max(1, abs(sh.Volume)) and s2.isValid() and o1 == o2
    if not same:
        bad.append(name)
print(("REPRODUCED (STEP round trip changes " + ", ".join(bad) + ")") if bad else "NOT_REPRODUCED (both sweeps round-trip with the same volume and face orientation)")
