#!/bin/sh
# Prepare the persistent directories and invoke the Forge Docker Compose intake.
set -eu
repo=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$repo"
mkdir -p "${TABOR_WORK_DIR:-./work/factory}" "${TABOR_SPE_REPO:-./work/inputs/spe}" "${TABOR_SDK_REPO:-./work/inputs/sdk}" "${TABOR_EXPORT_DIR:-./work/inputs/export}" "${TABOR_AUDIT_DIR:-./work/inputs/audit}"
case ${1:-up} in
  build) exec docker compose -f compose.yaml build factory ;;
  up) shift 2>/dev/null || :; [ "$#" -eq 0 ] || { echo 'usage: factory.sh up' >&2; exit 2; }; exec docker compose -f compose.yaml up --build --abort-on-container-exit --exit-code-from factory factory ;;
  reviewed-probe) exec docker compose -f compose.yaml run --rm factory --reviewed-audit /inputs/audit ;;
  install-deps) exec docker compose -f compose.yaml run --rm factory --install-deps ;;
  replay)
    [ "$#" -eq 2 ] || { echo 'usage: factory.sh replay RUN-NAME' >&2; exit 2; }
    case $2 in *[!a-zA-Z0-9_-]*|'') echo 'invalid run name' >&2; exit 2;; esac
    mkdir -p "${TABOR_WORK_DIR:-./work/factory}/replays"
    exec docker compose -f compose.yaml run --rm --user 1000:1000 --entrypoint python3 factory \
      /usr/local/bin/replay-debian-build /inputs/export/manifest.json --output "/work/replays/$2" --execute ;;
  *) echo 'usage: factory.sh [build|up|reviewed-probe|install-deps|replay RUN-NAME]' >&2; exit 2 ;;
esac
