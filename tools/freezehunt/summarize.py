# 各ジョブの結果（<root>/<job>/steps.jsonl, gdbstacks.txt）をまとめて report.md と findings.json を作る。
#   python3 summarize.py <root> <report.md> [findings.json]
import collections
import json
import os
import re
import sys

ROOT, REPORT = sys.argv[1], sys.argv[2]
FINDINGS = sys.argv[3] if len(sys.argv) > 3 else None
OURS = re.compile(r"\b(App|Gui|Part|PartGui|PartDesign|PartDesignGui|Base|Import|ImportGui|Mesh|MeshGui|"
                  r"Sketcher|SketcherGui|Spreadsheet|TechDraw|Draft|Unified\w*|Assembly\w*|Materials)::")
OCC = re.compile(r"\b(BRep\w*|BOP\w*|IntTools\w*|Geom\w*|TopExp\w*|TopoDS\w*|XCAF\w*|STEP\w*|IGES\w*|"
                 r"Poly\w*|IMeshTools\w*|BRepMesh\w*|ShapeFix\w*|Standard\w*|TDF\w*|TNaming\w*|NCollection\w*)")
COIN = re.compile(r"\bSo[A-Z]\w*::")
FUNC = re.compile(r"#\d+\s+(?:0x[0-9a-f]+ in )?(.+?) \(")

rows, stacks = [], collections.defaultdict(list)
for job in sorted(os.listdir(ROOT)):
    d = os.path.join(ROOT, job)
    p = os.path.join(d, "steps.jsonl")
    if not os.path.isfile(p):
        continue
    done = False
    for ln in open(p):
        try:
            r = json.loads(ln)
        except ValueError:
            continue
        if r["step"] == "_done":
            done = True
            continue
        r["job"] = job
        rows.append(r)
    if not done:
        rows.append({"job": job, "step": "(did not finish)", "ms": -1, "error": "no _done line"})
    g = os.path.join(d, "gdbstacks.txt")
    if os.path.isfile(g):
        cur = None
        for ln in open(g, errors="replace"):
            if ln.startswith("### "):
                m = re.match(r"### (?:HANG \S+ in )?(?:step|after): (.*?)( stale=.*)?$", ln.strip())
                cur = (job, m.group(1) if m else ln.strip())
                stacks[cur].append([])
            elif ln.startswith("#") and cur:
                m = FUNC.match(ln)
                if m:
                    stacks[cur][-1].append(m.group(1))


def where(frames):
    """呼び出し場所の要約: FreeCAD の関数のいちばん深いものと、その下の OCC/Coin の関数。"""
    ours = next((f for f in frames if OURS.search(f)), None)
    lib = next((f for f in frames if OCC.search(f) or COIN.search(f)), None)
    short = lambda f: re.sub(r"\(.*", "", f)[:110] if f else "-"  # noqa: E731
    return "%s ← %s" % (short(lib), short(ours))


out = []
w = out.append
w("# Freeze hunt report\n")
ok_jobs = sorted({r["job"] for r in rows})
w("Jobs: %d, steps: %d\n" % (len(ok_jobs), len(rows)))
w("## Slowest steps (window not answering)\n")
w("| ms | job | step | where (gdb samples) |\n|---:|---|---|---|")
for r in sorted(rows, key=lambda r: -r["ms"])[:50]:
    if r["ms"] < 300:
        break
    smp = stacks.get((r["job"], r["step"]), [])
    top = collections.Counter(where(f) for f in smp if f).most_common(2)
    w("| %d | %s | %s | %s |" % (r["ms"], r["job"], r["step"],
                                  "<br>".join("%d× %s" % (n, k) for k, n in top) or ""))
w("\n## Stalls after the step returned (gaps over 100 ms while idle)\n")
w("| longest ms | total ms | job | step |\n|---:|---:|---|---|")
aft = [(max(r.get("after") or [0]), sum(r.get("after") or []), r) for r in rows]
for mx, tot, r in sorted(aft, key=lambda x: -x[0])[:30]:
    if mx < 200:
        break
    w("| %d | %d | %s | %s |" % (mx, tot, r["job"], r["step"]))
w("\n## Errors, dialogs, unfinished\n")
for r in rows:
    if r.get("error") or r.get("modals"):
        w("- %s / %s: %s %s" % (r["job"], r["step"], r.get("error", ""), "; ".join(r.get("modals", []))))
w("\n## Where the main thread was, over all samples\n")
allw = collections.Counter()
for k, smp in stacks.items():
    for f in smp:
        if f:
            allw[where(f)] += 1
w("| samples | where |\n|---:|---|")
for k, n in allw.most_common(40):
    w("| %d | %s |" % (n, k))
w("\n## Slowest step by kind (job → worst step)\n")
best = {}
for r in rows:
    if r["ms"] > best.get(r["job"], {"ms": -2})["ms"]:
        best[r["job"]] = r
for j in sorted(best):
    w("- %s: %s %d ms" % (j, best[j]["step"], best[j]["ms"]))
open(REPORT, "w").write("\n".join(out) + "\n")
if FINDINGS:
    json.dump({"rows": rows, "where": allw.most_common(200)}, open(FINDINGS, "w"), ensure_ascii=False, indent=1)
print("\n".join(out[:60]))
