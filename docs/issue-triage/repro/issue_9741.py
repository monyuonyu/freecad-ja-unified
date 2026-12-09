# Issue 9741: Part.BSplineCurve.interpolate(PeriodicFlag=True) gives a curve that is not fully periodic:
# multiplicities [2,1,...,1,2] instead of all 1, and the curve is not symmetric for symmetric input points.
# Checks: isPeriodic(), multiplicities, and whether the curve is symmetric: points alternate z=+1/-1 on a
# circle, so the curve at the parameter of point k and the mirrored point should have opposite z.
import FreeCAD, Part
ci = Part.Circle(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 10)
pts = ci.discretize(13)[:-1]
off = 1
for p in pts:
    p.z += off
    off = -off
bs = Part.BSplineCurve()
bs.interpolate(Points=pts, PeriodicFlag=True)
mults = bs.getMultiplicities()
print("isPeriodic", bs.isPeriodic(), "mults", mults)
# sample midpoints between consecutive interpolation points: by symmetry |z| should be equal at all of them
knots = bs.getKnots()
zs = []
for i in range(len(knots) - 1):
    u = 0.5 * (knots[i] + knots[i + 1])
    zs.append(abs(bs.value(u).z))
spread = max(zs) - min(zs)
print("mid |z| min %.6f max %.6f spread %.6f" % (min(zs), max(zs), spread))
if (not bs.isPeriodic()) or any(m != 1 for m in mults) or spread > 1e-6:
    print("REPRODUCED periodic interpolation not uniformly periodic (mults %s, |z| spread %.4g)" % (mults, spread))
else:
    print("NOT_REPRODUCED periodic interpolation is uniform")
