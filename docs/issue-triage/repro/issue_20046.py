# Issue 20046: a link to an object in another file that has been moved shows an empty LinkedObject;
# the reference (file + object name) is not shown, so the user cannot see what to fix.
import FreeCAD as App, os, tempfile, shutil, zipfile
T = tempfile.mkdtemp()
d1 = App.newDocument("one"); d1.addObject("PartDesign::Body", "Body"); d1.saveAs(os.path.join(T, "one.FCStd"))
m = App.newDocument("Main"); m.saveAs(os.path.join(T, "Main.FCStd")); l = m.addObject("App::Link", "Link"); l.LinkedObject = d1.Body
m.save(); App.closeDocument("Main"); App.closeDocument("one")
os.mkdir(os.path.join(T, "sub")); shutil.move(os.path.join(T, "one.FCStd"), os.path.join(T, "sub", "one.FCStd"))
m = App.openDocument(os.path.join(T, "Main.FCStd")); m.recompute()
l = m.getObject("Link")
print("LinkedObject:", l.LinkedObject, "| status:", l.getStatusString())
# is the reference still kept anywhere visible from Python?
kept = None
try:
    kept = l.getPropertyByName("LinkedObject")
except Exception as e: kept = e
print("getPropertyByName:", kept)
m.saveAs(os.path.join(T, "Main2.FCStd"))
xml = zipfile.ZipFile(os.path.join(T, "Main2.FCStd")).read("Document.xml").decode()
kept_in_file = "one.FCStd" in xml
print("reference kept in the re-saved file:", kept_in_file)
shutil.rmtree(T)
if l.LinkedObject is None: print("REPRODUCED: the broken link shows an empty LinkedObject (reference kept in file: %s)" % kept_in_file)
else: print("NOT_REPRODUCED: LinkedObject still shows", l.LinkedObject)
