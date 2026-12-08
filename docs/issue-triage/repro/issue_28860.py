# Issue 28860: in the reporter's file a PartDesign Pipe with Multisection fails with only
# "A fatal error occurred when making the pipe" (the real reason is swallowed by catch(...)).
import os
import FreeCAD as App
path = os.path.join(os.environ["TRIAGE_DL"], "28860", "saw.FCStd")
doc = App.openDocument(path)
pipes = [o for o in doc.Objects if "Pipe" in o.TypeId]
for o in pipes:
    o.touch()
doc.recompute()
bad = []
for o in pipes:
    print(o.Name, o.TypeId, o.State, "Transition", o.Transition, "Mode", o.Mode,
          "sections", len(o.Sections), "spine", o.Spine[0].Name if o.Spine else None)
    if "Invalid" in o.State:
        bad.append(o.Name)
print(("REPRODUCED failing pipes: %s" % bad) if bad else "NOT_REPRODUCED")
