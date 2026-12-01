#!/usr/bin/env python3
"""本家に返した修正の表を、GitHub の PR の状態から作り直して README に書く。

  tools/upstream_prs.py          README の <!-- upstream-prs:start --> 〜 end を書き直す
  tools/upstream_prs.py --print  表を標準出力に出すだけ

一覧は docs/upstream-prs.json（日本語の要約・見送りの理由・本家が実装し直したときのコミット）。
状態は gh で読む: 取り込み（merged）、審査中（open）、閉じた（reimplemented があれば「本家が実装し直して取り込み」、
note があれば「見送り」）。
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "docs", "upstream-prs.json")
README = os.path.join(HERE, "README.md")
START, END = "<!-- upstream-prs:start -->", "<!-- upstream-prs:end -->"


def pr_state(repo, n):
    out = subprocess.run(["gh", "pr", "view", str(n), "--repo", repo, "--json", "state,mergedAt"],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    return d["state"], (d.get("mergedAt") or "")[:10]


def render():
    data = json.load(open(DATA, encoding="utf-8"))
    lines = []
    for proj in data["projects"]:
        repo = proj["repo"]
        rows, count = [], {"merged": 0, "reimpl": 0, "open": 0, "declined": 0}
        for p in proj["prs"]:
            state, merged = pr_state(repo, p["n"])
            link = "[#%d](https://github.com/%s/pull/%d)" % (p["n"], repo, p["n"])
            if state == "MERGED":
                mark, count["merged"] = "✅ 取り込み済み（%s）" % merged, count["merged"] + 1
            elif state == "OPEN":
                mark, count["open"] = "⏳ 審査中", count["open"] + 1
            elif p.get("reimplemented"):
                r = p["reimplemented"]
                commit_like = all(c in "0123456789abcdef." for c in r)
                how = "master の %s" % r if commit_like else r
                mark, count["reimpl"] = "☑️ 本家が実装し直して取り込み（%s）" % how, count["reimpl"] + 1
            else:
                mark, count["declined"] = "— 見送り（%s）" % p.get("note", "閉じられた").replace("見送り: ", ""), \
                    count["declined"] + 1
            rows.append("| %s | %s | %s |" % (link, p["ja"], mark))
        lines.append("### %s" % proj["name"])
        lines.append("")
        lines.append("取り込み済み %d・本家が実装し直して取り込み %d・審査中 %d・見送り %d（%d 本）"
                     % (count["merged"], count["reimpl"], count["open"], count["declined"], len(rows)))
        lines.append("")
        lines.append("| PR | 内容 | 状態 |")
        lines.append("|---|---|---|")
        lines += rows
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main():
    table = render()
    if "--print" in sys.argv:
        sys.stdout.write(table)
        return
    s = open(README, encoding="utf-8").read()
    if START not in s or END not in s:
        sys.exit("README に %s と %s が無い" % (START, END))
    a, rest = s.split(START, 1)
    _, b = rest.split(END, 1)
    open(README, "w", encoding="utf-8").write(a + START + "\n" + table + END + b)
    print("README の本家に返した修正を更新した")


if __name__ == "__main__":
    main()
