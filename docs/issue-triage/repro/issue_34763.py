# Issue 34763: exporting the Part::Mirroring of a simple copy of a body to STEP crashes FreeCAD
# (the reporter's sample.FCStd; the shapes carry an edge without a 3D curve: "BRepAdaptor_Curve::No geometry").
# Check (child process per case, so a crash is observed): export Part__Mirroring, Body001 and Body
# to STEP with Import.export, as loaded and after a recompute; also report shape validity.
import FreeCAD as App, os, sys, subprocess, tempfile
FILE = os.path.join(os.environ["TRIAGE_DL"], "34763", "sample.FCStd")
mode = os.environ.get("I34763_CHILD")
if mode:
    name, how = mode.split(":")
    import Import, Part
    doc = App.openDocument(FILE)
    if how == "recompute":
        doc.recompute()
    o = doc.getObject(name)
    sh = o.Shape
    if sh.isNull():
        print("CHILD null shape"); sys.stdout.flush(); os._exit(0)
    nogeo = 0
    for e in sh.Edges:
        try:
            e.Curve
        except Exception:
            nogeo += 1
    print("CHILD shape valid", sh.isValid(), "edges", len(sh.Edges), "edges without curve", nogeo); sys.stdout.flush()
    out = os.path.join(tempfile.mkdtemp(), name + ".step")
    Import.export([o], out)
    print("CHILD exported", os.path.getsize(out) if os.path.exists(out) else "no file"); sys.stdout.flush()
    os._exit(0)
exe = sys.executable if "FreeCAD" in os.path.basename(sys.executable) else "/home/shota/freecad-src/build/release/bin/FreeCADCmd"
bad = []
for name in ("Part__Mirroring", "Body001", "Body"):
    for how in ("loaded", "recompute"):
        env = dict(os.environ, I34763_CHILD=name + ":" + how)
        r = subprocess.run([exe, os.path.abspath(__file__)], env=env, capture_output=True, text=True, timeout=250)
        ch = [l for l in r.stdout.splitlines() if l.startswith("CHILD")]
        print(name, how, "rc", r.returncode, ch, (r.stderr + r.stdout).strip().splitlines()[-3:] if not ch else "")
        if "OSError: Could not open" in r.stderr + r.stdout:
            print("UNCLEAR: the sample file could not be opened"); sys.exit(0)
        if any("null shape" in l for l in ch):
            print("UNCLEAR: the sample loads with a null shape for", name); continue
        if r.returncode != 0 or not any("exported" in l for l in ch):
            bad.append((name, how, r.returncode))
print("REPRODUCED (STEP export crashed/failed: %s)" % bad if bad else
      "NOT_REPRODUCED (all three shapes export to STEP without a crash, as loaded and recomputed)")
