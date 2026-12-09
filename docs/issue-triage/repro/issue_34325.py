# Issue 34325: the Nastran mesh loader (MeshInput::LoadNastran) keeps the raw GRID ids as point
# indices of the triangles while the point array is numbered 0..n-1, so a file whose node ids are
# not 1..n gives facets with out-of-range indices (heap overflow in MeshKernel::Merge).
# Loads a 3-node file with ids 100/200/300 in a child FreeCADCmd (it may crash) and checks the mesh.
import sys, os, subprocess, tempfile
if os.environ.get("ISSUE34325_CHILD"):
    import Mesh
    m = Mesh.Mesh(os.environ["ISSUE34325_CHILD"])
    idx = [i for f in m.Facets for i in f.PointIndices]
    print("CHILD points", m.CountPoints, "facets", m.CountFacets, "indices", idx, "area", round(m.Area, 4))
    sys.stdout.flush()
    os._exit(0)
d = tempfile.mkdtemp()
nas = os.path.join(d, "crash.nas")
open(nas, "w").write("GRID    100             1.0     0.0     0.0\n"
                     "GRID    200             0.0     1.0     0.0\n"
                     "GRID    300             0.0     0.0     1.0\n"
                     "CTRIA3  1       0       100     200     300\n")
exe = os.environ.get("FREECADCMD") or sys.executable
env = dict(os.environ, ISSUE34325_CHILD=nas)
r = subprocess.run([exe, os.path.abspath(__file__)], env=env, capture_output=True, text=True, timeout=120)
line = [l for l in r.stdout.splitlines() if l.startswith("CHILD")]
print("child exit", r.returncode, line, r.stderr.strip().splitlines()[-1:] if r.stderr.strip() else "")
ok = line and "points 3 facets 1" in line[0] and abs(float(line[0].split("area")[1]) - 0.866) < 1e-3
if ok:
    print("NOT_REPRODUCED: one triangle on the three nodes")
else:
    print("REPRODUCED: the Nastran file with node ids 100/200/300 does not load as one triangle")
