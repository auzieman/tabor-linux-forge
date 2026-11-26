#!/bin/bash
# Persistent cross-build workbench for big packages (firefox, webkit). Same root tarball, SDK and
# package repositories as the factory sbuild, kept in /srv/data1/tabor-workbench/NAME so each fix
# resumes the build (dpkg-buildpackage -nc) instead of rebuilding from scratch. A package goes back
# to the factory only after it builds end to end here.
#   workbench.sh NAME DSC EXTRA_REPO [PROFILES] [JOBS]      first run sets up, later runs resume
set -euo pipefail
NAME=$1; DSC=$2; EXTRA=$3; PROFILES=${4:-cross,nocheck}; JOBS=${5:-24}
B=/srv/data1/tabor-build/linux-live-001
W=/srv/data1/tabor-workbench/$NAME; R=$W/root; CACHE=/srv/data1/tabor-apt-cache/workbench-$NAME
SDK=/srv/data1/tabor-shared-sdk/26ffb70b80ed99a56a5a8f091efb40162d61786ed00a0e138dea90228c746f3f/usr/lib/tabor-spe-toolchain
mkdir -p $W $CACHE
NS=(systemd-nspawn -q --timezone=off -D $R --bind-ro=$SDK:/usr/lib/tabor-spe-toolchain
    --bind-ro=/srv/data1/tabor-gcc14-repository-20261113-005:/srv/tabor-sdk-packages
    --bind-ro=$EXTRA:/srv/tabor-extra-packages --bind=$CACHE:/var/cache/apt/archives
    --setenv=QEMU_CPU=e500v2 --setenv=DEBIAN_FRONTEND=noninteractive --setenv=OMP_NUM_THREADS=$JOBS)
if [ ! -f $W/setup.done ]; then
  [ -d $R/etc ] || { mkdir -p $R; tar -xf $B/work/gcc14-shared-buildd-20261113-008/trixie-amd64.tar -C $R; }
  echo "deb [trusted=yes] file:/srv/tabor-extra-packages ./" > $R/etc/apt/sources.list.d/tabor-extra.list
  echo "deb [trusted=yes] file:/srv/tabor-sdk-packages ./" > $R/etc/apt/sources.list.d/tabor-sdk.list
  mkdir -p $R/build/src; cp $(dirname $DSC)/$(basename $DSC .dsc)*.* $(dirname $DSC)/*.orig*.tar.* $R/build/src/ 2>/dev/null || true
  cp $DSC $R/build/src/
  "${NS[@]}" sh -ec "dpkg --configure -a; dpkg --add-architecture powerpcspe; apt-get update -q
    apt-get install -y -q build-essential fakeroot crossbuild-essential-powerpcspe
    cd /build && { [ -d tree ] || dpkg-source -x src/$(basename $DSC) tree; }
    apt-get build-dep -y -q -a powerpcspe -P $PROFILES ./tree
    grep -q ^builder: /etc/passwd || { echo builder:x:1000:1000::/home/builder:/bin/sh >> /etc/passwd; echo builder:x:1000: >> /etc/group; mkdir -p /home/builder; chown 1000:1000 /home/builder; }; chown -R 1000:1000 /build"
  touch $W/setup.done
fi
NC=; [ -f $W/build.started ] && NC=-nc; touch $W/build.started
"${NS[@]}" --user=builder --chdir=/build/tree env DEB_BUILD_OPTIONS="nocheck parallel=$JOBS" \
  dpkg-buildpackage -a powerpcspe -P$PROFILES -b -uc -us $NC 2>&1 | tee -a $W/build.log | tail -40
