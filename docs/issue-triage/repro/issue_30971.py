# Issue 30971: a PolarPattern of a SubtractivePipe (on a Revolution) gives some wrong occurrences.
# Opens the reporter's file and compares the volume removed by the pattern with N times the volume
# removed by the single pipe (the cuts do not overlap), for a few occurrence counts.
import FreeCAD as App, os, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "30971", "BUG_polar_pattern_of_subtractive_pipe.FCStd"))
doc.recompute()
rev, pipe, pat = doc.getObject("Revolution"), doc.getObject("SubtractivePipe"), doc.getObject("PolarPattern")
one = rev.Shape.Volume - pipe.Shape.Volume
P("one cut removes %.4f" % one)
bad = []
for n in (2, 3, 5, 6):
    pat.Occurrences = n
    doc.recompute()
    removed = rev.Shape.Volume - pat.Shape.Volume
    ok = abs(removed - n * one) < 1e-3 * max(1.0, n * one) and pat.Shape.isValid()
    P("n=%d removed %.4f expected %.4f valid %s faces %d" % (n, removed, n * one, pat.Shape.isValid(), len(pat.Shape.Faces)))
    if not ok:
        bad.append(n)
P("REPRODUCED (wrong for n=%s)" % bad if bad else "NOT_REPRODUCED (all counts remove N x the single cut)")
