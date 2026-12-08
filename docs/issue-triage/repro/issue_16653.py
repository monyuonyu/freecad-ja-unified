# Issue 16653: in the attached RFID_crahsing.FCStd, changing Pad001 of the Body labelled "Box" from 50 mm to
# 40 mm made FreeCAD crash with SIGSEGV in Data::ElementNameComparator while PartDesign::Fillet::execute
# built the element map (TopoShape::makeShapeWithElementMap). Check: open the file, set the length,
# recompute, and report whether the process survives and which features end up invalid.
import FreeCAD, os, sys
path = os.path.join(os.environ["TRIAGE_DL"], "16653", "RFID_crahsing.FCStd")
doc = FreeCAD.openDocument(path)
doc.recompute()
bodies = [o for o in doc.Objects if o.TypeId == "PartDesign::Body" and o.Label == "Box"]
if not bodies:
    print("ERROR: no Body labelled Box:", [(o.Name, o.Label) for o in doc.Objects if o.TypeId == "PartDesign::Body"])
    sys.exit(0)
body = bodies[0]
pads = [o for o in body.Group if o.Label == "Pad001" and o.TypeId == "PartDesign::Pad"]
pad = pads[0] if pads else [o for o in body.Group if o.TypeId == "PartDesign::Pad" and abs(o.Length.Value - 50) < 1e-6][0]
print("pad", pad.Name, pad.Label, pad.Length)
bad0 = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
print("invalid before:", bad0)
sys.stdout.flush()
pad.Length = 40
doc.recompute()
print("survived recompute after 40 mm")
sys.stdout.flush()
pad.Length = 50
doc.recompute()
pad.Length = 40
doc.recompute()
bad = [(o.Name, o.State) for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
print("invalid after:", bad)
tip = body.Tip
print("tip", tip.Name, "valid", tip.Shape.isValid(), "volume", round(tip.Shape.Volume, 3))
print("NOT_REPRODUCED: no crash after changing Pad001 50->40 (twice)")
