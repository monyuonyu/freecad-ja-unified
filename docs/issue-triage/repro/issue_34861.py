# Issue 34861: mapped edge names of a Python-built Part.Compound(faces) depend on the order of the
# faces: rebuilding with the same faces reversed, a stored mapped name resolves to another edge
# or to an index that does not exist. Check: the reporter's script.
import FreeCAD as App
import Part

doc = App.newDocument("compound_names")
box = doc.addObject("Part::Box", "Box")
doc.recompute()
faces = box.Shape.Faces


def ends(edge):
    return sorted((round(v.X, 6), round(v.Y, 6), round(v.Z, 6)) for v in edge.Vertexes)


first = Part.Compound(faces)                       # faces in their own order
stored = {}                                        # mapped name -> end points of that edge
for i, e in enumerate(first.Edges, 1):
    name = first.getElementMappedName("Edge%d" % i)
    if name:
        stored[name] = ends(e)
print("first build: %d of %d edges have a mapped name" % (len(stored), len(first.Edges)))

second = Part.Compound(list(reversed(faces)))      # the same faces, reversed order
missing = wrong = same = invalid = 0
for name, was in stored.items():
    indexed = second.getElementIndexedName(name)
    if isinstance(indexed, (tuple, list)):
        indexed = indexed[0]
    if not indexed or not indexed.startswith("Edge"):
        missing += 1
        continue
    try:
        now = ends(second.getElement(indexed))
    except Exception as ex:                        # the name maps to an index the shape does not have
        invalid += 1
        print("  INVALID: %s -> %s: %s" % (name, indexed, ex))
        continue
    if now == was:
        same += 1
    else:
        wrong += 1
        print("  WRONG: %s was %s, now %s (%s)" % (name, was, now, indexed))
print("second build (same faces, reversed order): same %d, missing %d, invalid index %d, WRONG edge %d" % (same, missing, invalid, wrong))

print("mapped names in first build:", len(stored))
if wrong or invalid:
    print("REPRODUCED (same faces reversed: %d names to a different edge, %d to a missing index)" % (wrong, invalid))
elif not stored:
    print("NOT_REPRODUCED (Part.Compound gives no mapped edge names in this build)")
else:
    print("NOT_REPRODUCED (every stored name resolves to the same edge or is missing)")
