# Issue 26994 (also #20641): exporting a PartDesign Boolean cut whose tool is a SubShapeBinder (reporter's
# "Problem part v3.FCStd", object "boolean cut") gives a STEP that crashes on import / a 3MF/STL that slicers
# reject. Check in child FreeCADCmd processes: export the Boolean to STEP (Import.export) and STL
# (Mesh.export); read the STEP back (Part.read and Import.insert) and compare solids/volume with the Boolean's
# own shape; check the STL mesh is solid with the same volume.
import FreeCAD as App, os, sys, subprocess, tempfile
FILE = os.path.join(os.environ.get("TRIAGE_DL", ""), "26994", "Problem part v3.FCStd")
mode = os.environ.get("I26994_CHILD")
def out(*a):
    sys.stdout.write(" ".join(str(x) for x in a) + "\n"); sys.stdout.flush()
if mode:
    step = mode + ".step"; stl = mode + ".stl"
    if not os.path.exists(step):
        doc = App.openDocument(FILE); doc.recompute()
        b = doc.getObject("Boolean")
        out("CHILD boolean valid", b.Shape.isValid(), "solids", len(b.Shape.Solids), "vol %.3f" % b.Shape.Volume)
        import Import, Mesh
        Import.export([b], step)
        Mesh.export([b], stl)
        out("CHILD exported", os.path.getsize(step), os.path.getsize(stl))
    else:
        import Part, Import, Mesh
        s = Part.read(step)
        out("CHILD Part.read solids", len(s.Solids), "valid", s.isValid(), "vol %.3f" % s.Volume)
        d = App.newDocument("R"); Import.insert(step, d.Name)
        vols = [o.Shape.Volume for o in d.Objects if hasattr(o, "Shape") and o.Shape.Solids]
        out("CHILD Import.insert objects", len(d.Objects), "solid vols", ["%.3f" % v for v in vols])
        m = Mesh.Mesh(stl)
        out("CHILD STL facets", m.CountFacets, "solid", m.isSolid(), "nonmanifold", m.hasNonManifolds(), "vol %.3f" % m.Volume)
    os._exit(0)
exe = os.path.join(App.getHomePath(), "bin", "FreeCADCmd")
base = os.path.join(tempfile.mkdtemp(), "b")
lines = []
for stage in ("export", "import"):
    r = subprocess.run([exe, os.path.abspath(__file__)], env=dict(os.environ, I26994_CHILD=base), capture_output=True, text=True, timeout=280)
    got = [l for l in r.stdout.splitlines() if l.startswith("CHILD")]
    print(stage, "rc", r.returncode); [print("  ", l) for l in got]
    lines += got
    if r.returncode != 0:
        print("REPRODUCED: the %s step crashed (rc %d)" % (stage, r.returncode)); os._exit(0)
import re
def vol(tag):
    for l in lines:
        if tag in l:
            m = re.search(r"vol ([0-9.]+)", l); return float(m.group(1)) if m else None
vb, vs, vm = vol("boolean valid"), vol("Part.read"), vol("STL facets")
ok = vb and vs and abs(vb - vs) < 1e-3 * vb and vm and abs(vb - vm) < 1e-2 * vb and any("solid True" in l for l in lines)
print("NOT_REPRODUCED: STEP and STL keep the Boolean's solid and volume" if ok else
      "REPRODUCED: exported files differ from the Boolean (volumes %s / %s / %s)" % (vb, vs, vm))
