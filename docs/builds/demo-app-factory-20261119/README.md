# Demo app factory — 2026-11-19

The [selected app catalog](../../../profiles/demo-app-factory-20261119.json)
records every requested app slot, a pinned Debian source where one is ready for
the normal builder, and source-intake gates for Ephoto, E-Jamz, Ecrire, Evisum,
Pluma and Midori. The catalog includes the AlpinEifyd commit, recipe and
upstream archive checksums for the four E apps; these are candidate inputs,
not Debian packages or target acceptance.

The [nine-source factory plan](../../../exports/demo-app-factory-20261119/apps-factory-20261119.json)
was submitted to the R730 as `apps-factory-20261119-001`. It caps concurrent
workers at two and each source at two build jobs. The existing controller
prepares pinned source changes, reuses qualified receipts, asks Debian dose
which selected sources are dependency-ready, builds only those through sbuild,
re-audits after new artifacts, and retains blocked/failure queues. APT
acquisition retries are bounded. A source/build failure with unchanged inputs
is held for review; retry requires changed inputs or a newly ready dependency
closure. The current A1222 installation is not modified by this factory pass.

The first dependency audit reports `gobject-introspection` ready. The other
selected sources have these first unsatisfied requirements:

| Source | First reported blocker |
| --- | --- |
| patched EFL | `libgstreamer-plugins-base1.0-dev:powerpcspe` |
| GTK3 | `gir1.2-cairo-1.0-dev:powerpcspe` |
| Geany, NetSurf, Audacious | `libgtk-3-dev:powerpcspe` |
| GIMP | `gegl:powerpcspe (>= 1:0.4.62)` |
| Mousepad | `libgspell-1-dev:powerpcspe` |
| LibreOffice | `g++:powerpcspe (>= 4:12)` |

These are the first explanations from one dose audit, not exhaustive closure
or reasons to remove normal Debian features. `gst-plugins-base1.0` is pinned
in the existing builder inventory and is the next small producer candidate.
Cairo was previously built without the required GIR development output; an
unchanged rebuild would not fix that. GEGL and gspell lack accepted source
intake in the current builder. No broad dependency universe was dispatched.

The single-source `apps-factory-gst-20261119-001` pass is queued after the
first factory run. It will audit `gst-plugins-base1.0` and build it only if
Debian reports its dependencies ready. A separately scoped EFL pass is queued
behind that producer receipt; it rechecks the patched EFL dependency closure
and stops with retained fallout if another prerequisite is missing. This is a
bounded producer/recheck chain, not an unchanged retry of a failed compile.

## 19 November follow-up receipts

The first factory run completed with dependency fallout: eight selected sources
were held, rather than compiled with incomplete dependencies. Its GTK3 blocker
advanced to `gir1.2-gdkpixbuf-2.0-dev`; Geany, NetSurf and Audacious still wait
for GTK3. The GStreamer-base producer was held on
`libgstreamer1.0-dev:powerpcspe (>= 1.26.0)`. The patched EFL recheck completed
with the original `libgstreamer-plugins-base1.0-dev` blocker, as expected because
the producer produced no new binary.

A bounded `gstreamer1.0` source pass was then submitted as
`apps-factory-gstreamer-core-20261119-001`. It is the immediate producer for
the missing GStreamer development package, and its own dependency audit will
decide whether it can build. A separate `mesa-demos` source pass,
`apps-factory-mesa-demos-20261119-001`, is queued after that run to provide GL
diagnostic utilities if its Debian dependencies are ready. Both runs use a
single source, one controller worker and two build jobs; neither changes the
A1222 installation. Review their receipts before scheduling another producer
or EFL retry. The reviewed plans are in the toolchain project at
`profiles/sbuild/apps-factory-gstreamer-core-20261119.json` and
`profiles/sbuild/apps-factory-mesa-demos-20261119.json`.

The GStreamer core audit passed and sbuild started, but its dependency-install
step failed before compilation. The retained `sbuild.log` identifies a concrete
chain: `gstreamer1.0` needs `dh-sequence-gir`, which resolves through target
`gobject-introspection` and `binutils-powerpc-linux-gnuspe`, whose native SDK
dependency is `tabor-spe-toolchain:amd64 (= 14.2.0+spe5)`. That exact 609 MB
SDK `.deb` exists in the qualified R730 work area but was absent from this
sbuild resolver's package universe. This is an archive/index or root-input
issue to reconcile before re-running GStreamer; an unchanged source retry is
held. The independently queued Mesa demos pass stopped at its earlier dose
gate because `libdecor-0-dev:powerpcspe` is absent. It did not reach the SDK
dependency path or produce `glxinfo`.

The board's `tabor` account belongs to group `sudo`, but there is no installed
`sudo` package or candidate in its local APT indexes. Debian Trixie source
`sudo 1.9.16p2-3+deb13u2` was acquired through signed APT source metadata,
with all four files and checksums pinned in the toolchain's
`profiles/sudo-sources-20261119.lock.json`. Its Debian copyright lists ISC,
BSD, GPL-2+, Zlib and other included notices; the original copyright file is kept in
the cached source. A single-source `apps-factory-sudo-20261119-001` pass
followed Mesa demos and passed its dependency gate and sbuild. Its artifact
was then indexed and installed as described below.

The sudo pass completed without build fallout. Its
`sudo_1.9.16p2-3+deb13u2_powerpcspe.deb` SHA-256 is
`c0a7b9296cb224d08644b913ac04fcd16c68eff47923339d13369e56da188403`.
After transfer to the A1222, the hash was rechecked, a Debian
`dpkg-scanpackages` stanza was added to its local overlay, and `apt-get -s`
selected only `sudo`. APT then installed it; `dpkg -C` is clean and
`sudo -l -U tabor` reports `(ALL : ALL) ALL`. Interactive password entry has
not been tested at the console.

The subsequent `apps-factory-utilities-audio-20261119-001` run selects twelve
already pinned sources: `alsa-utils`, `usbutils`, PulseAudio, PipeWire,
`gdk-pixbuf`, Cairo, GTK3, Geany, NetSurf, Audacious, Mousepad and GIMP. Its
controller limits compilation to two workers and two jobs per source, and
retains each dependency blocker rather than replaying it unchanged. This is a
broader user-facing batch following the initial gates, not evidence that all
twelve will build. `pciutils 1:3.13.0-2` was separately cached from signed
Debian Trixie source metadata and pinned in
`profiles/pciutils-sources-20261119.lock.json`; its single-source `apps-factory-pciutils-20261119-001` pass is queued
after the utility/audio batch for a separate dose gate. The board's ALSA kernel card and PCM nodes exist, but no
`aplay`, `amixer`, PulseAudio or PipeWire executable is installed yet.

The running A1222 kernel log contains an amdgpu BAR0 resize `-22` error during
boot, but the filtered log has no later GPU fault, reset or ring timeout. This
is only a diagnostic observation: Xorg still has glamor disabled, and there is
no current GPU renderer result for the E session.

The A1222's current and rotated `tabor` E logs show E compositor initialization
completing, then repeated
`evas_render_rendering_wait() timeout waiting for async rendering` messages.
The rotated log also has an Elementary wrong-parent diagnostic around the
session's shutdown. Xorg initialized the Composite extension and its
configuration explicitly disables glamor. None of these logs names the E
compositor mode selected by the user or explicitly reports a driver rejection.
Treat the attempted mode as failed on hardware; keep software E and accelerated
GL diagnosis separate until a mode-specific error or controlled test is captured.
