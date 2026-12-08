# Issue 14993: an App::PropertyEnumeration read in an expression gives its index directly, but its string when
# reached through an App::PropertyLink (Holder.Ref.Mode).
import FreeCAD as App
doc = App.newDocument("E")
src = doc.addObject("App::FeaturePython", "Src")
src.addProperty("App::PropertyEnumeration", "Mode")
src.Mode = ["A", "B", "C"]
src.Mode = "B"
h = doc.addObject("App::FeaturePython", "Holder")
h.addProperty("App::PropertyLink", "Ref")
h.Ref = src
out = doc.addObject("App::FeaturePython", "Out")
out.addProperty("App::PropertyString", "Direct")
out.addProperty("App::PropertyString", "ViaLink")
out.setExpression("Direct", "str(Src.Mode)")
out.setExpression("ViaLink", "str(Holder.Ref.Mode)")
doc.recompute()
print("direct", repr(out.Direct), "via link", repr(out.ViaLink))
print(("REPRODUCED (direct %r, via link %r)" % (out.Direct, out.ViaLink)) if out.Direct != out.ViaLink else "NOT_REPRODUCED")
