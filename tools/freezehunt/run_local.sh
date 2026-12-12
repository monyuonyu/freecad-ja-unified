#!/bin/bash
# 手元（Linux・WSL）で固まり探しを流す。Actions の freezehunt.yml と同じ中身。
#   tools/freezehunt/run_local.sh <FreeCAD の bin フォルダ> <結果フォルダ> [種類...]
# 例: run_local.sh ~/fc/build/release/bin /tmp/fh boxes-M nested-M body-L
# 種類は <kind>-<S|M|L>。省略すると全部（10 種類 × 3 大きさ）。
# 同時に走らせる数は FH_JOBS（既定 2）。1 本ずつメモリ上限 FH_MEM（既定 4G）で包む。
set -u
BIN=$1; ROOT=$2; shift 2
HERE=$(cd "$(dirname "$0")" && pwd)
JOBS=${FH_JOBS:-2}
# Xvfb に描かせる。WSL では WSLg の Wayland が見えていて、Qt がそちらにつなごうとして止まる
unset WAYLAND_DISPLAY
export QT_QPA_PLATFORM=xcb
MEM=${FH_MEM:-4G}
if [ $# -eq 0 ]; then
    set --
    for k in boxes overlap param body links nested mesh bigface sketch step; do
        for s in S M L; do set -- "$@" "$k-$s"; done
    done
fi
mkdir -p "$ROOT"

one() {
    local job=$1 kind=${1%-*} size=${1##*-}
    local out="$ROOT/$job" ext=FCStd
    [ "$kind" = step ] && ext=step
    rm -rf "$out"; mkdir -p "$out"
    local home; home=$(mktemp -d)
    local wrap=()
    if command -v systemd-run > /dev/null && systemctl --user is-system-running > /dev/null 2>&1; then
        wrap=(systemd-run --user --scope -q -p MemoryMax=$MEM -p MemorySwapMax=0)
    fi
    HOME=$home timeout 1800 "${wrap[@]}" "$BIN/FreeCADCmd" "$HERE/models.py" -- "$kind" "$size" "$out/model.$ext" \
        > "$out/model.log" 2>&1
    python3 -I "$HERE/sampler.py" "$out" 300 &
    local sampler=$!
    HOME=$home FH_MODEL="$out/model.$ext" FH_KIND="$job" FH_OUT="$out" LANG=C.UTF-8 \
        timeout 75m "${wrap[@]}" xvfb-run -a -s "-screen 0 1600x1000x24" "$BIN/FreeCAD" "$HERE/hunt.py" \
        > "$out/freecad.log" 2>&1
    echo "$job exit $?"
    sleep 1; kill $sampler 2> /dev/null
    rm -rf "$home" "$out/saved.FCStd" "$out/saved.FCStd1" "$out/out.step" "$out/out.stl" "$out/model.$ext"
}

running=0
for job in "$@"; do
    one "$job" &
    running=$((running + 1))
    if [ $running -ge "$JOBS" ]; then
        wait -n
        running=$((running - 1))
    fi
done
wait
python3 -I "$HERE/summarize.py" "$ROOT" "$ROOT/report.md" "$ROOT/findings.json" > /dev/null
echo "report: $ROOT/report.md"
