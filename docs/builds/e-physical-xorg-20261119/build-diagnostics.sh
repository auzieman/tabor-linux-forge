#!/bin/sh
# Build the process-local A1222 diagnostics with a qualified GCC14 SPE SDK.
# Usage: build-diagnostics.sh /path/to/powerpc-linux-gnuspe-gcc /path/to/x11-stage
set -eu
test "$#" -eq 2
CC=$1
STAGE=$2
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
test -x "$CC"
test -f "$STAGE/usr/include/X11/Xlib.h"
test -f "$STAGE/usr/lib/libX11.so"
test "$($CC -dumpfullversion | cut -d. -f1)" = 14
FLAGS='-O2 -mcpu=8548 -mabi=spe -mspe -mfloat-gprs=double'
# Word splitting of the fixed ABI flag list is intentional.
# shellcheck disable=SC2086
"$CC" $FLAGS -fPIC -shared -I"$STAGE/usr/include" -L"$STAGE/usr/lib" \
    -Wl,-rpath-link,"$STAGE/usr/lib" \
    -o "$HERE/ecore-x-format32-override.so" "$HERE/ecore-x-format32-override.c" -lX11 -ldl
# shellcheck disable=SC2086
"$CC" $FLAGS -I"$STAGE/usr/include" -L"$STAGE/usr/lib" \
    -Wl,-rpath-link,"$STAGE/usr/lib" \
    -o "$HERE/dnd-probe" "$HERE/dnd-probe.c" -lX11 -ldl
# shellcheck disable=SC2086
"$CC" $FLAGS -I"$STAGE/usr/include" -L"$STAGE/usr/lib" \
    -Wl,-rpath-link,"$STAGE/usr/lib" \
    -o "$HERE/x8-shot" "$HERE/x8-shot.c" -lX11
sha256sum "$HERE/ecore-x-format32-override.so" "$HERE/dnd-probe" "$HERE/x8-shot"
