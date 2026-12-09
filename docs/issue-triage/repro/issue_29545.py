# Issue 29545: in Assembly, a Link with negative Scale (mirror on X) gets an extra offset on a Fixed
# joint between the part's LCS (which has a non-zero AttachmentOffset on X) and a sketch point.
# Opens the reporter's test.FCStd, sets the LCS AttachmentOffset x = 1 mm, solves the assembly, and
# compares, for every joint, the global position of its two references (LCS origin vs sketch vertex).
import FreeCAD as App, os, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "29545", "test.FCStd"))
asm = doc.getObject("Assembly")
lcs = doc.getObject("LCS")
P("LCS offset before", lcs.AttachmentOffset.Base)
lcs.AttachmentOffset = App.Placement(App.Vector(1, 0, 0), lcs.AttachmentOffset.Rotation)
doc.recompute()
for n in ("Part", "Part001"):
    l = doc.getObject(n)
    P(n, "LinkedObject", l.LinkedObject.Name, "Scale", tuple(round(v, 3) for v in l.ScaleVector))
asm.solve()
doc.recompute()

def gpos(ref):
    obj, subs = ref
    sub = subs[0] if subs else ""
    # take the element part (last token) and the object path
    path = obj.Name + "." + sub
    so = asm.getSubObject(path)
    elem = sub.split(".")[-1]
    if elem.startswith("Vertex"):
        return so.Point if hasattr(so, "Point") else so.Vertexes[0].Point
    # an object (LCS/point): origin of its accumulated matrix
    objpath = path[: len(path) - len(elem)] if elem else path
    r = asm.getSubObject(objpath, retType=2)
    m = [x for x in (r if isinstance(r, tuple) else (r,)) if isinstance(x, App.Matrix)][0]
    return m.multiply(App.Vector(0, 0, 0))

bad = []
for j in doc.getObject("Joints").Group:
    if not hasattr(j, "Reference1") or j.Reference1 is None:
        continue
    try:
        a = gpos(j.Reference1); b = gpos(j.Reference2)
    except Exception as e:
        P(j.Name, "ref error", e, j.Reference1, j.Reference2); continue
    d = (a - b).Length
    P(j.Name, j.Reference1[1], j.Reference2[1], "A", a, "B", b, "dist %.4f" % d)
    if d > 1e-3:
        bad.append((j.Name, round(d, 4)))
P(("REPRODUCED gap on " + str(bad)) if bad else "NOT_REPRODUCED all joint references coincide")
