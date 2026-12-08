# Issue 20837: About > Copy to clipboard is slow the first time. ProgramInformation::getIfcInfo
# (src/App/ProgramInformation.cpp) imports the whole ifcopenshell module only to read its version.
# Time that import against reading the version from the package metadata.
import time, sys
t0 = time.time()
try:
    import importlib.metadata as md
    mv = md.version("ifcopenshell")
except Exception as e:
    mv = "n/a (%s)" % type(e).__name__
t_meta = time.time() - t0
t0 = time.time()
try:
    import ifcopenshell
    iv = ifcopenshell.version
except Exception as e:
    iv = "n/a (%s)" % e
t_imp = time.time() - t0
print("metadata version %s in %.3fs; import ifcopenshell -> %s in %.3fs" % (mv, t_meta, iv, t_imp))
if t_imp > 1.0:
    print("REPRODUCED: importing ifcopenshell for its version takes %.1fs" % t_imp)
elif iv.startswith("n/a"):
    print("NOT_REPRODUCED: ifcopenshell is not installed in this build, nothing to wait for")
else:
    print("NOT_REPRODUCED: the import takes only %.2fs here" % t_imp)
