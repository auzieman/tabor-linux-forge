#!/bin/sh
# Attempt Debian build-dependency installation in a disposable side container.
set -eu
if [ "$#" -lt 6 ]; then
  echo "usage: $0 IMAGE SPE_REPO SDK_REPO DOWNLOAD_CACHE OUTPUT_DIR SOURCE..." >&2
  exit 2
fi
image=$1; spe_repo=$2; sdk_repo=$3; download_cache=$4; output=$5
shift 5
for path in "$spe_repo" "$sdk_repo" "$download_cache" "$output"; do
  case $path in /*) ;; *) echo "mount path must be absolute: $path" >&2; exit 2;; esac
  test -d "$path" || { echo "missing directory: $path" >&2; exit 2; }
done
snapshot=${TABOR_DEBIAN_SNAPSHOT:-20261102T220000Z}
case $snapshot in *[!0-9TZ]*|'') echo 'invalid snapshot identifier' >&2; exit 2;; esac
docker run --rm --cpus=2 --memory=4g --entrypoint /bin/sh \
  -v "$spe_repo:/spe:ro" -v "$sdk_repo:/sdk:ro" \
  -v "$download_cache:/existing-cache:ro" -v "$output:/results" \
  -e "TABOR_DEBIAN_SNAPSHOT=$snapshot" -e QEMU_CPU=e500v2 "$image" -c '
set -eu
mkdir -p /results/archives /results/archives/partial
for f in /existing-cache/*.deb; do
  [ -f "$f" ] || continue
  [ -e "/results/archives/${f##*/}" ] || ln -s "$f" "/results/archives/${f##*/}"
done
dpkg --add-architecture powerpcspe
rm -f /etc/apt/sources.list.d/debian.sources
printf "deb [arch=amd64 check-valid-until=no] https://snapshot.debian.org/archive/debian/%s/ trixie main\ndeb-src [check-valid-until=no] https://snapshot.debian.org/archive/debian/%s/ trixie main\ndeb [trusted=yes] file:/spe ./\ndeb [trusted=yes] file:/sdk ./\n" "$TABOR_DEBIAN_SNAPSHOT" "$TABOR_DEBIAN_SNAPSHOT" > /etc/apt/sources.list
apt-get update > /results/update.log 2>&1
failed=0
for package do
  case "$package" in *[!a-zA-Z0-9+.-]*|"") echo "invalid source name: $package" >&2; exit 2;; esac
  if DEBIAN_FRONTEND=noninteractive apt-get -y --no-remove --no-install-recommends -P cross,nocheck \
       -o Dir::Cache::archives=/results/archives --host-architecture powerpcspe \
       build-dep "$package" > "/results/$package-build-dep.log" 2>&1; then
    echo 0 > "/results/$package-exit"
  else
    code=$?; echo "$code" > "/results/$package-exit"; failed=1
  fi
done
exit "$failed"
' sh "$@"
