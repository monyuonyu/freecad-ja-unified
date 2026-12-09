#!/usr/bin/env python3
"""The ledger of FreeCAD issues examined for freecad-plus (formerly freecad-ja-unified): every issue looked at, taken or
not, with the reason (docs/issue-triage/ledger.jsonl, one JSON object a line; the latest line of
an issue wins). Writes docs/issue-triage/README.md from it.

usage: issue_triage.py add '{"issue": 12345, ...}'   add (or update) one issue
       issue_triage.py render                         write README.md
Fields: issue, title, area, date (examined), stage (選別 / 再現 / 修正 / 取り込み済み),
verdict (取り込む / 見送り / 保留 / 本家で直っている / うちで直っている), reason (日本語), version (the build checked),
repro (a file in docs/issue-triage/repro, or ""), commit (the fix in unified-ui, or "")"""
import json
import os
import sys

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "issue-triage")
LEDGER = os.path.join(HERE, "ledger.jsonl")
FIELDS = ("issue", "title", "area", "date", "stage", "verdict", "reason", "version", "repro", "commit")
VERDICTS = ("取り込む", "見送り", "保留", "本家で直っている", "うちで直っている")


def load():
    out = {}
    if os.path.exists(LEDGER):
        for line in open(LEDGER, encoding="utf-8"):
            if line.strip():
                d = json.loads(line)
                out[int(d["issue"])] = {**out.get(int(d["issue"]), {}), **d}
    return out


def add(entry):
    unknown = set(entry) - set(FIELDS)
    if unknown:
        raise SystemExit("unknown fields: %s" % sorted(unknown))
    if "issue" not in entry or not entry.get("reason"):
        raise SystemExit("issue and reason are required")
    if entry.get("verdict") and entry["verdict"] not in VERDICTS:
        raise SystemExit("verdict is one of %s" % (VERDICTS,))
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def coverage(rows):
    """「開いている M 件のうち N 件」: M と、その時点で開いていた番号は .progress.json（sweep のたびに gh で取り直す）。"""
    prog = os.path.join(HERE, ".progress.json")
    if not os.path.exists(prog):
        return ""
    p = json.load(open(prog, encoding="utf-8"))
    opened = set(p.get("open", []))
    seen = sum(1 for d in rows if int(d["issue"]) in opened)
    return "網羅: %s 時点で本家に開いている issue %d 件のうち %d 件を見た（残り %d 件。続きは `.progress.json` の順）。" % (
        p.get("open_as_of", "?"), len(opened), seen, len(opened) - seen)


def render():
    rows = sorted(load().values(), key=lambda d: (VERDICTS.index(d.get("verdict", "保留")) if d.get("verdict") in VERDICTS else 9, int(d["issue"])))
    count = {}
    for d in rows:
        count[d.get("verdict", "保留")] = count.get(d.get("verdict", "保留"), 0) + 1
    lines = [
        "# 本家 FreeCAD の issue の仕分け",
        "",
        "本家で開いたままの不具合の報告を、この改良版で確かめて、直して取り込むかを決めた記録。",
        "取り込んだものも見送ったものも、全部その理由を残す（正本は `ledger.jsonl`、この表は `tools/issue_triage.py render` で作る）。",
        "再現は `repro/issue_<番号>.py`（REPRODUCED か NOT_REPRODUCED を出す）。添付ファイルの置き場所は環境変数（`TRIAGE_DL`・`TRIAGE_PILOT`）で、FreeCADCmd は `FREECADCMD` で渡す。",
        "",
        "段階: 選別＝読んで決めた／再現＝この版で動かして決めた／修正＝直した。判定: 取り込む・見送り・保留・本家で直っている・うちで直っている（本家ではまだ起きるが、この改良版の前からのパッチで直っている）。",
        "",
        "見た issue: %d 件（%s）" % (len(rows), "、".join("%s %d" % (k, v) for k, v in count.items())),
        "",
        coverage(rows),
        "",
        "| issue | 分野 | 判定 | 段階 | 理由 | 確かめた版 | 再現 | 修正 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for d in rows:
        n = int(d["issue"])
        repro = "[%s](repro/%s)" % (d["repro"], d["repro"]) if d.get("repro") else ""
        lines.append("| [#%d](https://github.com/FreeCAD/FreeCAD/issues/%d) %s | %s | %s | %s | %s | %s | %s | %s |" % (
            n, n, d.get("title", "").replace("|", "\\|"), d.get("area", ""), d.get("verdict", ""), d.get("stage", ""),
            d.get("reason", "").replace("|", "\\|").replace("\n", " "), d.get("version", ""), repro, d.get("commit", "")))
    open(os.path.join(HERE, "README.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("%d issues -> %s" % (len(rows), os.path.join(HERE, "README.md")))


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "add":
        add(json.loads(sys.argv[2]))
    elif len(sys.argv) == 2 and sys.argv[1] == "render":
        render()
    else:
        raise SystemExit(__doc__)
