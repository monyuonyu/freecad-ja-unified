# Issue 24996: PartDesign AdditivePipe with a profile that has an island (a tube section) loses the hole
# when the path (a Draft Wire) is made closed: the result becomes one filled shell instead of a hollow pipe.
# Check: on the reporter's file, compare shells/volume with the open path and with Wire.Closed = True.
import os, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/24996/AdditivePipe_Closed_Path.FCStd")
w = doc.getObject("Wire"); p = doc.getObject("AdditivePipe")
res = {}
for closed in (False, True):
    w.Closed = closed
    for o in doc.Objects:
        o.touch()
    doc.recompute()
    sh = p.Shape
    res[closed] = (len(sh.Solids), len(sh.Shells), round(sh.Volume, 3), sh.isValid())
    print("Closed=%s state=%s solids=%d shells=%d volume=%.3f valid=%s" % ((closed, p.State) + res[closed]))
if res[True][1] < 2:
    print("REPRODUCED: with a closed path the island is lost (%d shell)" % res[True][1])
else:
    print("NOT_REPRODUCED: closed path keeps the inner shell")
