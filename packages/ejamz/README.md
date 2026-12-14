# E-Jamz Debian source intake

This packaging targets the E-Jamz 0.1.1 source at commit
`1acd64a398972f51da3cf4333f6c934615e17988`. The original archive URL and
SHA-256, and the hashes of the generated Debian source package, are in
`profiles/ejamz-source-20261119.lock.json`. The corresponding AlpinEifyd
recipe is the starting point for asset generation and its license notices.

To recreate a source package, download the pinned archive as
`ejamz_0.1.1.orig.tar.gz`, extract it into `ejamz-0.1.1`, copy this directory's
`debian/` into that tree, and run `dpkg-source -b ejamz-0.1.1` beside the
original archive. Build with Debian sbuild and the normal GCC14 powerpcspe
inputs. The target compiler builds the player; native Edje and fontTools
generate the theme and font. The binary and its required theme are kept in
one package so an architecture-only build does not silently omit player data.

The source invokes GStreamer playback and its equalizer and PulseAudio sink.
For MOD, S3M and XM tracker files it launches `ffmpeg` with `libopenmpt`,
followed by a GStreamer raw-audio pipeline. The declared runtime dependencies
retain the AlpinE plugin families and add Debian's separate PulseAudio plugin.
Neither a source package nor a successful build proves a working sound device,
PulseAudio service, decoder or physical playback. Verify those on the board.

The first APT cross-dependency probe reported `libgstreamer1.0-dev` unavailable
and `libefl-all-dev` not coinstallable in its selected package pool. A follow-up
found the matching EFL architecture-independent data packages had already been
built but excluded from the audit. After correcting the audit and verifying the
data package hashes and ELF-free payloads, the E-Jamz blocker advanced to
`libgstreamer1.0-dev`.

The factory run `audio-ejamz-chromium-20261119-001` includes GStreamer core,
base/good/bad/ugly plugins, gst-libav, FFmpeg, libopenmpt, PulseAudio,
PipeWire, EFL and E-Jamz alongside the Chromium toolchain producers. The
[audio source lock](../../profiles/ejamz-audio-sources-20261119.lock.json)
records authenticated frozen Debian inputs for the newly added sources. The
run is a set of attempts and dependency rechecks, not a claim that E-Jamz or
all audio packages have built, been installed or passed physical playback.
