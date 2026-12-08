# Issue 34860: Document.save() reports "Failed to write all data to file Permission denied" on a
# writable file when errno still holds an old EACCES (Base::Writer::checkErrNo reads errno without
# clearing it first). Check on Linux: set the thread's errno to EACCES through libc
# __errno_location, then save; a correct writer must not fail.
import FreeCAD as App, ctypes, os, tempfile
libc = ctypes.CDLL(None)
libc.__errno_location.restype = ctypes.POINTER(ctypes.c_int)
doc = App.newDocument("stale_errno")
doc.addObject("Part::Box", "Box"); doc.recompute()
doc.saveAs(os.path.join(tempfile.mkdtemp(), "stale_errno.FCStd"))
print("saveAs ok")
fails = []
for code, name in ((13, "EACCES"), (28, "ENOSPC"), (0, "none")):
    libc.__errno_location()[0] = code
    try:
        doc.save(); print(name, "save ok")
    except Exception as e:
        print(name, "save failed:", e); fails.append(name)
if [f for f in fails if f != "none"]:
    print("REPRODUCED (a stale errno %s makes a correct save fail)" % fails)
else:
    print("NOT_REPRODUCED (save succeeds whatever errno held before)")
