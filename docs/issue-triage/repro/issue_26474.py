# Issue 26474: a Frozen/Detached SubShapeBinder that binds geometry from another file still makes
# FreeCAD load that other file when the binder's file is opened.
# Builds src.FCStd (a Box), then two files each with one SubShapeBinder bound to the box in src:
# one set to Frozen, one set to Detached, plus a third file holding a copy of the Detached binder
# (the reporter's "copy the SSB to another file"). Each file is reopened alone and the check is
# whether src gets loaded as well.
import os, tempfile
import FreeCAD as App

d = tempfile.mkdtemp(prefix="i26474_")
src = App.newDocument("src")
box = src.addObject("Part::Box", "Box")
src.recompute()
src.saveAs(os.path.join(d, "src.FCStd"))

results = {}
for mode in ("Frozen", "Detached"):
    doc = App.newDocument("b_" + mode)
    path = os.path.join(d, "b_%s.FCStd" % mode)
    doc.saveAs(path)  # an external link needs a saved owner document
    ssb = doc.addObject("PartDesign::SubShapeBinder", "Binder")
    ssb.Support = [(box, ("Face1",))]
    doc.recompute()
    ssb.BindMode = mode
    doc.recompute()
    print(mode, "Support after setting mode:", ssb.Support)
    doc.save()
    if mode == "Detached":
        cp = App.newDocument("copy_det")
        cp.saveAs(os.path.join(d, "copy_det.FCStd"))
        cp.copyObject(ssb, False)
        cp.recompute()
        cp.save()
        App.closeDocument(cp.Name)
    App.closeDocument(doc.Name)

App.closeDocument(src.Name)

for name in ("b_Frozen", "b_Detached", "copy_det"):
    for n in list(App.listDocuments()):
        App.closeDocument(n)
    doc = App.openDocument(os.path.join(d, name + ".FCStd"))
    loaded = sorted(App.listDocuments().keys())
    results[name] = "src" in loaded
    print(name, "open documents after opening:", loaded)

# Frozen keeps Support on purpose (so it can be unfrozen) and loading src there is expected
# (PartialLoad is the switch for that); the bug claim is about Detached binders.
bad = [k for k in ("b_Detached", "copy_det") if results[k]]
print(("REPRODUCED src loaded by %s" % bad) if bad else "NOT_REPRODUCED detached binders do not load src %r" % results)
