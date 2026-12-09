# Issue 34830: TopoShape.makeOffset2D on the face of a font glyph ("a" of Noto Sans Regular)
# crashes inside BRepOffsetAPI_MakeOffset: the first call turns into CADKernelError
# "...has crashed!", the second call in the same process segfaults FreeCAD.
# The offsets run in a forked child so the parent can report a segfault.
# Run with FreeCADCmd. Needs Noto Sans Regular (path from NOTO_SANS or the usual Debian/Arch places).
import os, sys
import Part

cands = [os.environ.get("NOTO_SANS", ""),
         "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
         "/usr/share/fonts/noto/NotoSans-Regular.ttf"]
font = next((p for p in cands if p and os.path.exists(p)), None)
if not font:
    print("NOT_REPRODUCED (Noto Sans Regular not found, nothing checked)")
    sys.exit(0)

face = Part.Face(Part.makeWireString("a", font, 10, 0)[0], "Part::FaceMakerBullseye")
print("face valid:", face.isValid())
sys.stdout.flush()

pid = os.fork()
if pid == 0:
    msgs = []
    for i in range(2):
        try:
            r = face.makeOffset2D(-0.05, 0, False, False)
            msgs.append("call %d ok valid=%s area=%.4f" % (i + 1, r.isValid(), r.Area))
        except Exception as e:
            msgs.append("call %d raised %s: %s" % (i + 1, type(e).__name__, e))
        print(msgs[-1]); sys.stdout.flush()
    crashed = any("crashed" in m for m in msgs)
    os._exit(3 if crashed else 0)

_, status = os.waitpid(pid, 0)
if os.WIFSIGNALED(status):
    print("REPRODUCED (child killed by signal %d during makeOffset2D)" % os.WTERMSIG(status))
elif os.WEXITSTATUS(status) == 3:
    print("REPRODUCED (BRepOffsetAPI_MakeOffset reported a crash, process survived)")
else:
    print("NOT_REPRODUCED (both offsets returned normally)")
