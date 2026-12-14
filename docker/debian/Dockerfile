# Override with a reviewed image digest for a release export.
ARG DEBIAN_IMAGE=debian:trixie-slim
FROM ${DEBIAN_IMAGE}
ARG SNAPSHOT=20261102T220000Z
RUN rm -f /etc/apt/sources.list.d/debian.sources && \
    printf 'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/%s/ trixie main\n' "$SNAPSHOT" > /etc/apt/sources.list && \
    apt-get -o APT::Update::Error-Mode=any update && \
    apt-get install -y --no-install-recommends ca-certificates && \
    sed -i 's|http://snapshot|https://snapshot|' /etc/apt/sources.list && \
    apt-get -o APT::Update::Error-Mode=any update && \
    apt_version="$(apt-cache madison apt | awk 'NR == 1 { print $3 }')" && \
    test -n "$apt_version" && \
    apt-get install -y --allow-downgrades --no-install-recommends "apt=$apt_version" sbuild mmdebstrap \
      uidmap python3 python3-debian dose-builddebcheck gnupg \
      dpkg-dev build-essential xz-utils zstd file qemu-user-static && \
    rm -rf /var/lib/apt/lists/*
RUN useradd --create-home --uid 1000 builder && mkdir /results && chown builder /results
COPY scripts/replay-debian-build.py /usr/local/bin/replay-debian-build
COPY scripts/binary_package_completeness.py /usr/local/bin/binary_package_completeness.py
COPY scripts/report-apt-probe.py /usr/local/bin/report-apt-probe
COPY scripts/report-apt-probe.py /usr/local/bin/report-apt-probe.py
COPY scripts/probe-reviewed-build-requests.py /usr/local/bin/probe-reviewed-build-requests.py
COPY docker/debian/factory.py /usr/local/bin/tabor-factory
USER builder
WORKDIR /results
ENTRYPOINT ["python3", "/usr/local/bin/replay-debian-build"]
