# Issue 34841: "import FreeCAD" from a plain Python script deletes modules (and other names the init
# script reuses) that the caller imported before it, because FreeCADInit.py runs in __main__'s globals
# and Transient.cleanup() deletes every module there.
# Run with the build's own Python (not FreeCADCmd): python3 issue_34841.py <dir holding FreeCAD.so>
# Check: re, Path and a caller variable named utils must survive "import FreeCAD".
import os, re, sys, tempfile
from pathlib import Path
utils = "caller"
sys.path.insert(0, sys.argv[1])
tmp = tempfile.mkdtemp()
os.environ["FREECAD_USER_HOME"] = tmp
os.environ["FREECAD_USER_DATA"] = tmp
import FreeCAD
print("FreeCAD", FreeCAD.Version()[:3])
missing = [n for n in ("re", "Path", "utils") if n not in globals()]
changed = [n for n in ("Path", "utils") if n in globals() and {"Path": globals()[n] is sys.modules["pathlib"].Path, "utils": globals()[n] == "caller"}[n] is False]
if missing or changed:
    print("REPRODUCED: import FreeCAD removed %s / changed %s in the caller's globals" % (missing, changed))
else:
    print("NOT_REPRODUCED: the caller's globals are intact (re.sub -> %s)" % re.sub("a", "b", "a"))
