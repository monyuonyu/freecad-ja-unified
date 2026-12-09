#!/usr/bin/env python3
"""The ledger of FreeCAD pull requests examined for freecad-plus: every open upstream PR looked at, taken
or not, with the reason (docs/pr-triage/ledger.jsonl, one JSON object a line; the latest line of a PR wins).
Writes docs/pr-triage/README.md from it. Same verdicts as tools/issue_triage.py, plus 取り込み済み.

usage: pr_triage.py add '{"pr": 12345, ...}'   add (or update) one PR
       pr_triage.py render                      write README.md
Fields: pr, title, author, area, date (examined), stage (選別 / 再現 / 修正 / 取り込み済み),
verdict (取り込む / 見送り / 保留 / 本家で直っている / うちで直っている / 取り込み済み), reason (日本語),
issues (related upstream issue numbers, a list), version (the build checked), repro (a script in
docs/issue-triage/repro, or ""), patch (the queued patch file name
in the triage queue, or ""), commit (the commit in unified-ui, or the patch under patches/freecad, or "")"""
import json
import os
import sys

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "pr-triage")
LEDGER = os.path.join(HERE, "ledger.jsonl")
FIELDS = ("pr", "title", "author", "area", "date", "stage", "verdict", "reason", "issues", "version", "repro", "patch", "commit")
VERDICTS = ("取り込む", "取り込み済み", "見送り", "保留", "本家で直っている", "うちで直っている")


def load():
    out = {}
    if os.path.exists(LEDGER):
        for line in open(LEDGER, encoding="utf-8"):
            if line.strip():
                d = json.loads(line)
                out[int(d["pr"])] = {**out.get(int(d["pr"]), {}), **d}
    return out


def add(entry):
    unknown = set(entry) - set(FIELDS)
    if unknown:
        raise SystemExit("unknown fields: %s" % sorted(unknown))
    if "pr" not in entry or not entry.get("reason"):
        raise SystemExit("pr and reason are required")
    if entry.get("verdict") and entry["verdict"] not in VERDICTS:
        raise SystemExit("verdict is one of %s" % (VERDICTS,))
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def coverage(rows):
    prog = os.path.join(HERE, ".progress.json")
    if not os.path.exists(prog):
        return ""
    p = json.load(open(prog, encoding="utf-8"))
    opened = set(p.get("open", []))
    seen = sum(1 for d in rows if int(d["pr"]) in opened)
    return "網羅: %s 時点で本家に開いている PR %d 件のうち %d 件を見た（残り %d 件。続きは `.progress.json` の順）。" % (
        p.get("open_as_of", "?"), len(opened), seen, len(opened) - seen)


def render():
    rows = sorted(load().values(), key=lambda d: (VERDICTS.index(d["verdict"]) if d.get("verdict") in VERDICTS else 9,
                                                  -int(d["pr"])))
    count = {}
    for d in rows:
        count[d.get("verdict", "保留")] = count.get(d.get("verdict", "保留"), 0) + 1
    lines = [
        "# 本家 FreeCAD の PR の仕分け",
        "",
        "本家に出されていて、まだ本家に入っていない PR（pull request）を読んで、この改良版に取り込むかを決めた記録。",
        "取り込んだものも見送ったものも、全部その理由を残す（正本は `ledger.jsonl`、この表は `tools/pr_triage.py render` で作る）。",
        "issue の仕分けは [docs/issue-triage](../issue-triage/README.md)。取り込むときは作者の名前をコミットにそのまま残す。",
        "",
        "段階: 選別＝読んで決めた／再現＝この版で動かして決めた／修正＝取り込んだ。"
        "判定: 取り込む（これから取り込む）・取り込み済み・見送り・保留・本家で直っている（本家に入った、または別の形で直った）・"
        "うちで直っている（この改良版の別のパッチで既に直っている）。",
        "",
        "見た PR: %d 件（%s）" % (len(rows), "、".join("%s %d" % (k, v) for k, v in count.items())),
        "",
        coverage(rows),
        "",
        "| PR | 作者 | 分野 | 判定 | 段階 | 理由 | 関係する issue | 確かめた版 | 修正 |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for d in rows:
        n = int(d["pr"])
        issues = " ".join("[#%d](https://github.com/FreeCAD/FreeCAD/issues/%d)" % (i, i) for i in d.get("issues") or [])
        if d.get("repro"):
            d = {**d, "version": (d.get("version", "") + " [%s](../issue-triage/repro/%s)" % (d["repro"], d["repro"])).strip()}
        lines.append("| [#%d](https://github.com/FreeCAD/FreeCAD/pull/%d) %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            n, n, d.get("title", "").replace("|", "\\|"), d.get("author", ""), d.get("area", ""), d.get("verdict", ""),
            d.get("stage", ""), d.get("reason", "").replace("|", "\\|").replace("\n", " "), issues, d.get("version", ""),
            d.get("commit", "")))
    open(os.path.join(HERE, "README.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("%d PRs -> %s" % (len(rows), os.path.join(HERE, "README.md")))


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "add":
        add(json.loads(sys.argv[2]))
    elif len(sys.argv) == 2 and sys.argv[1] == "render":
        render()
    else:
        raise SystemExit(__doc__)
