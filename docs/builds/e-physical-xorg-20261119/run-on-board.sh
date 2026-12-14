#!/bin/sh
# Bounded physical Xorg test. Run as root on the A1222 after copying the
# two compiled diagnostics and x8-shot into the same bundle directory.
set -eu
BUNDLE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
OUT=/tmp/e-derf-validation-$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p "$OUT"
printf '%s\n' "$OUT" > "$BUNDLE/latest-output-path"
export DISPLAY=:0 XAUTHORITY=/root/.Xauthority
export ECORE_EVAS_ENGINE=software_x11 ELM_ENGINE=software_x11 E_CONF_PROFILE=standard
LIB=/usr/lib/powerpc-linux-gnuspe/libecore_x.so.1.28.1
EXPECTED=998aa110eed9f75643e6fd375808073071fc707c932f1d481b27792708883160
test "$(sha256sum "$LIB" | cut -d ' ' -f1)" = "$EXPECTED"
test -S /tmp/.X11-unix/X0
test -x "$BUNDLE/x8-shot" && test -x "$BUNDLE/dnd-probe"
test -f "$BUNDLE/ecore-x-format32-override.so"
if pgrep -x enlightenment >/dev/null; then
    echo 'Existing E process: refusing to disturb it' >&2
    exit 2
fi
cleanup() {
    if test -f "$OUT/elementary.pid"; then kill "$(cat "$OUT/elementary.pid")" 2>/dev/null || :; fi
    if test -f "$OUT/terminology.pid"; then kill "$(cat "$OUT/terminology.pid")" 2>/dev/null || :; fi
    if test -f "$OUT/e.pid"; then
        enlightenment_remote -exit >/dev/null 2>&1 || kill "$(cat "$OUT/e.pid")" 2>/dev/null || :
    fi
}
trap cleanup EXIT HUP INT TERM
set +e
"$BUNDLE/dnd-probe" > "$OUT/dnd-baseline.txt" 2>&1
echo $? > "$OUT/dnd-baseline.exit"
LD_PRELOAD="$BUNDLE/ecore-x-format32-override.so" "$BUNDLE/dnd-probe" > "$OUT/dnd-corrected.txt" 2>&1
echo $? > "$OUT/dnd-corrected.exit"
set -e
LD_PRELOAD="$BUNDLE/ecore-x-format32-override.so" enlightenment_start -nopause > "$OUT/e.log" 2>&1 &
echo $! > "$OUT/e.pid"
sleep 12
LD_PRELOAD="$BUNDLE/ecore-x-format32-override.so" elementary_test > "$OUT/elementary.log" 2>&1 &
echo $! > "$OUT/elementary.pid"
sleep 12
enlightenment_remote -efm-open-dir /root > "$OUT/efm-command.txt" 2>&1 || :
sleep 5
if command -v terminology >/dev/null 2>&1; then
    LD_PRELOAD="$BUNDLE/ecore-x-format32-override.so" terminology > "$OUT/terminology.log" 2>&1 &
    echo $! > "$OUT/terminology.pid"
    sleep 8
else
    echo 'terminology not installed' > "$OUT/terminology.txt"
fi
"$BUNDLE/x8-shot" "$OUT/screen.ppm" > "$OUT/screen-readback.txt"
sha256sum "$LIB" "$BUNDLE"/*.so "$BUNDLE"/dnd-probe "$BUNDLE"/x8-shot "$OUT/screen.ppm" > "$OUT/SHA256SUMS"
ps -eo pid,ppid,cmd | grep -E '[e]nlightenment|[e]lementary_test|[t]erminology|[X]org|[x]term' > "$OUT/processes.txt" || :
grep -aEi 'error|ERR|CRI|fail|missing|segmentation|cannot' "$OUT/e.log" "$OUT/elementary.log" > "$OUT/errors-selected.txt" || :
printf 'evidence=%s\n' "$OUT"
cat "$OUT/dnd-baseline.txt" "$OUT/dnd-corrected.txt" "$OUT/screen-readback.txt"
