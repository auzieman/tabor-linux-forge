# A1222 demo desktop checkpoint — 2026-11-19

The physical A1222 boots its current USB Trixie root into a `tabor` Xorg :0
Enlightenment session. Software X11/E and xterm are usable with the diagnostic
EFL `WM_STATE` byte-order override. The corrected EFL Debian package is not yet
installed, so this remains a diagnostic desktop, not accepted release media.

## Ready on the board

- The Debian `alpine-spin-wallpapers` package adds two CC0 SVG wallpaper choices.
  Its source commit, source hashes and built artifact hash are recorded in
  [the package README](../../../packages/alpine-spin-wallpapers/README.md).
- The demo user's `Pictures/Demo` has two 1920×1080 PNG renderings of those
  CC0 SVGs, plus two small EFL test images. The `Music/Demo` directory has one
  each of MOD, S3M and XM files from the operator's private collection. These
  sample audio files are not part of the repository or distributable image.
- An 8 GiB swap partition is active on the separate SATA SSD, while the USB
  root filesystem is unchanged. It is the first GPT partition, labeled
  `TABORSWAP`, and `/etc/fstab` activates it by filesystem UUID with `nofail`.
  At this checkpoint about 7.4 GiB RAM was
  available and swap use was zero, so memory pressure is not the current
  desktop bottleneck. No performance tunables were changed on that basis.
- Terminology `1.14.0-1+spe1` and its exact-version `terminology-data` are
  installed by APT. The physical Xorg [screen capture](terminology-running.png)
  shows Terminology painting a usable `tabor` shell inside the running E
  session. Its window interior measured 0% pure-black pixels in the X-server
  readback. The capture SHA-256 is
  `6fecd9f124e2a4da2c3115c82bf593023e570c316f6402b87415404f7fabcbde`.

## Package completion gate

Terminology's SPE executable was retained as
`terminology_1.14.0-1+spe1_powerpcspe.deb`, but that binary requires the exact
`terminology-data (= 1.14.0-1+spe1)` package. The cross-only build plan omitted
the native `Architecture: all` pass. The reviewed app export now carries a
separate bounded Terminology data plan, with the same pinned source patch and
version as the cross plan. The native data build used the retained patched
source DSC (SHA-256
`8115db7d37d8ed5fe3ee55fd476e6363882fe13b0d7269b315174ecd623c7637`)
and succeeded. The executable `.deb` SHA-256 is
`92b612f94a052fd3baac3ccb8fb597c4f08407b204eacec83b110a8f8f4ce878`;
the data `.deb` SHA-256 is
`9e247774e4ad1a82fe9ab0a85b3bd967b84c939e0eeeea3ce8f9473f181c8c56`.
APT simulated the pair with its one additional Evas engine dependency, then
installed and configured all three packages. `dpkg -C` reported no incomplete
packages, and Terminology launched visibly as `tabor`. The data `.deb` was
also indexed in the board's local APT overlay: `apt-cache policy` now selects
the same `1.14.0-1+spe1` version, so later APT installs can resolve the
dependency without a local package pathname. Apply this runtime
dependency check to every split app source in future passes.

## Requested apps and fix list

| Item | Current result | Next bounded gate |
| --- | --- | --- |
| E compositing mode | User reports the attempted mode failed. Current Xorg log shows the COMPOSITE extension initialized, but the modesetting configuration explicitly sets `AccelMethod "none"` and disables glamor. The current and rotated E logs contain Evas async-render timeouts; neither names the attempted mode or proves a driver defect. | Capture the selected E mode and its exact error; test software compositing separately from accelerated GL after the corrected EFL package is installed. See the [factory log review](../demo-app-factory-20261119/README.md). |
| Ephoto | AlpinEifyd source recipe inventoried; no Debian package built or app launched. Sample images are staged. | Pin upstream source/license and run one EFL-development dependency audit before a bounded Debian build. |
| E-Jamz | Debian source packaging is staged and queued as `chromium-ejamz-factory-20261119-001`. The APT cross probe reported EFL development coinstallation and GStreamer development dependencies unresolved; no SPE player or audio output is qualified. Three private module examples are staged. | Recheck the package as EFL and GStreamer outputs become available; validate playback and audio on the board. |
| Browser | Midori absent from the inspected frozen Debian source index; Firefox ESR requests an unqualified Rust/LLVM target stack. | Choose a source with a feasible SPE dependency audit; verify local and HTTPS pages. |
| Geany and Pluma | Geany's pinned Debian source is blocked by target GTK3 development packages; Pluma has no accepted source/build plan. | Qualify Cairo GIR and GTK3, then one Geany build. |
| Image editor | GIMP's pinned source is blocked by GEGL; no smaller editor has an accepted source/build plan. | Audit a smaller Debian candidate only if it has a shorter ready dependency closure. |
| Rear 256 GB USB | Not enumerated at this checkpoint; the visible USB mass-storage device is the existing 14 GB boot drive. | Recheck enumeration after the device/port is reseated, without writing or partitioning it. |
| `sudo` | Debian `sudo 1.9.16p2-3+deb13u2` was built on the R730, indexed in the board's local APT overlay and installed. `dpkg -C` is clean; `tabor` belongs to group `sudo`, and `sudo -l -U tabor` permits `(ALL : ALL) ALL`. | Confirm interactive password authentication at the physical console when convenient; the package and policy are ready. |
| GL diagnostic tools | Mesa GL/EGL libraries and `/dev/dri/card0` plus render node are present. No `glxinfo`, `glxgears`, `eglinfo` or Python runtime is installed. The current Xorg configuration explicitly disables GLX and DRI3 modules and glamor (`AccelMethod "none"`), although Xorg reports initializing GLX and DRI3 extensions. The `mesa-demos` source pass stopped at missing `libdecor-0-dev:powerpcspe`. The accepted Polaris cube was a separate staged diagnostic with `AMD_DEBUG=vs,ps`; normal mode was grey. | Qualify `libdecor-0-dev`, then build and install `mesa-demos`, capture renderer and failure logs under the current X session, and test accelerated X/E only with a recoverable configuration. Extension initialization by itself does not prove GPU rendering. |
| Hardware and audio utilities | `lsusb`, `lspci`, `aplay`, `amixer`, PulseAudio and PipeWire are absent. The kernel exposes `snd-soc-tabor` and one playback plus one capture PCM device under `/dev/snd`; this confirms hardware enumeration, not audible playback or E mixer integration. | The bounded utility/audio batch covers `usbutils`, `alsa-utils`, PulseAudio and PipeWire. Debian `pciutils` source is pinned for a later dose-gated build. Test ALSA playback and then E's mixer once user-space packages are installed. |

The upstream EFL big-endian correction and its physical diagnostic proof are
recorded in [the Xorg checkpoint](../e-physical-xorg-20261119/README.md).
The app source and dependency statuses are in the
[reviewed app pass](../../../exports/apps-build-passes-20261119/README.md).

## GPU desktop reconciliation

The running kernel has `amdgpu.polaris11_le_user_ib` enabled. The installed
Debian Mesa package has DRI links for software, nouveau, r300 and r600, but no
`radeonsi_dri.so`; its Gallium library SHA-256 is
`c6d95221a114d6efdc09425ce885aeb26493f88f3868bfea7fc43f491243149c`.
The previously tested console stack is a different, staged Mesa build with
`radeonsi` and `softpipe`, EGL and GLES2 enabled, and GLX disabled. Its Gallium
library SHA-256 is
`33485cdb9d7f4610c24a1ade2c0d092ec82a789099ed0dc63cfb864d6edd2d31`.
Its successful debug-mode KMS cube therefore does not establish that the
installed Debian Xorg/Mesa stack can accelerate the desktop. The test cube is
retained at `/opt/tabor-tests-20261115/kmscube`; its standalone staged runtime
has not been integrated as a Debian desktop driver.

The next driver deliverable is a Debian Mesa build containing the reviewed
big-endian Polaris fixes and RadeonSI, with X11 EGL/GLX support, complete
runtime and development package splits, and compiler/source provenance. Test
the renderer and a visible GL client under a recoverable Xorg configuration,
then E compositing and reboot persistence. Until these tests pass, retain the
current software-X configuration: it explicitly disables glamor and does not
prove an accelerated compositor. The known staged stack needed
`AMD_DEBUG=vs,ps`; normal mode rendered grey, so do not silently make the debug
setting a purportedly fixed default.

The R730 console-tested source has now been reconciled against the Debian
`25.0.7-2+deb13u1` source. A candidate Debian patch combines the existing
native-Python fix, the full source delta from the console-tested tree, and a
powerpcspe RadeonSI/ACO-without-LLVM selection. The combined patch SHA-256 is
`dc5583b902a887208b48016564559cf0c3a7676afd40993abde7a3c5a5605446`;
the upstream-driver source delta alone is
`647b8fda4f33c174a6d3af2c4fc36f07248e3388d4852bc848b02178a48fc46c`.
It applied cleanly to the pinned Debian source on the R730, and the resulting
`src` files matched the retained console-tested tree byte-for-byte. This is a
candidate derived from a retained build tree, not yet an independently
reviewed upstream patch series or hardware-qualified Debian desktop package.

The `mesa-radeonsi-factory-20261119-001` run was submitted with plan SHA-256
`f92336518aeb8625002431cc7fb83d4d7f2ff5c53450b2a2db49b09c6974f704`.
It stopped during source preparation: `dpkg-source` rejected upstream changes
that were applied outside the Debian quilt series. No Mesa compilation or
installation resulted. The candidate targeted `25.0.7-2+deb13u1+spe2`.

Subsequent review found Richard Gibbs' later hardware results in toolchain
commit `7493727aa4fb9204fa2305ad751e759e53db48c0`: the SPE hardware-tested
GLES2 stack used Mesa 26.2.3 and kernel 017, and the same report also records a
separate compile-only Debian Mesa 25.0.7 check. Its GLES2 dEQP run reported
17,041 passes, zero failures and additional unsupported/warning cases. These
are distinct from the earlier 25.0.7/kernel 016 cube captured in the candidate
above. Reconcile the later source and patch stack with the Debian target before
retrying; byte identity with the earlier source tree does not demonstrate
equivalence to derf's later stack. X11 renderer and E compositing validation
remain separate acceptance steps.

On 19 November, a timed-rollback physical Xorg test removed the GLX/DRI3
disables, requested glamor, and removed the forced software EFL engine. Xorg
reported `glamor X acceleration enabled on softpipe`, then failed with
`AddScreen/ScreenInit failed for driver 0` before an E session started. The
original Xorg and E-session files were restored with matching SHA-256 hashes;
the `tabor-e-session` service and E process returned. This test confirms that
removing the overrides with the currently installed Mesa stack does not yield
working accelerated compositing. It does not test derf's newer Mesa build.

Richard Gibbs' later kernel 019 result adds a relevant display-side fix:
`0037-amdgpu-dce11-be-host-byte-order-fb.patch` permits big-endian ADDFB2 and
corrects DCE11 framebuffer format handling. His A1222 results with that kernel
and the Mesa 26.2.3 RadeonSI bundle include correct HDMI framebuffer colors,
GL clear/draw and an ADDFB2 KMS cube; a later GLES2 regression retained zero
failures. The present board runs kernel 016, not that 019 build. ADDFB2 is a
plausible Xorg integration issue, but the Xorg error above did not identify the
failing ioctl, so do not describe it as proven. Reconcile kernel 019's exact
source, config, boot artifacts and module alongside Mesa; avoid replacing the
working boot stack until the paired test has a recovery path.

An R730-only candidate build `gpu-addfb2-016-candidate-20261119-001` applies
derf's exact 0037 patch (SHA-256
`582ee1f80cf7c356c983da147b29aec40711d25fb19fd2f0b5325ca5f9b35099`)
to a private copy of the retained 016 source and config, using its original
GCC14 `powerpc-linux-gnu` build image, two CPUs and no network. The patch
applies cleanly. This is an **016-plus-0037 candidate**, not derf's exact 019:
his 019 used 017 and the SPE GCC14 tabor3 SDK. The build is not installed or
booted and does not replace the need to reconcile his newer Mesa stack. It
retains `build.log`, `status` and resulting hashes on the R730.

The 016-plus-0037 candidate completed compilation with release
`6.12.113-tabor-e2e-016-addfb2`. Its `vmlinux` SHA-256 is
`05526e803a266557b825b61f7eb551a6e3e22f7a83e665500d5d7d28bf2ca1fb` and
`amdgpu.ko` SHA-256 is
`44b5114049a67c19819666be79e935b080d052720fdc0d5563d5e3fe7ebc9d59`.
It is not installed or booted. A second Mesa 25 candidate run
`mesa-radeonsi-factory-20261119-002` is queued behind the GIR retry, with the
upstream driver delta in a Debian quilt series and the rules change separately
pinned. Its source-preparation proof
`mesa-radeonsi-source-proof-20261119-002` passed; the older first candidate remains
historical evidence. These artifacts do not replace derf's later Mesa 26 test.

The 016-plus-0037 candidate now also has a separate R730 `boot-test-stage`
containing a generated U-Boot image, DTB, versioned modules and SHA-256 list;
its staging container completed successfully. It remains uninstalled. This is
a recoverable-test artifact to review alongside the known working boot files,
not a claim of equivalence to derf's exact kernel 019 or a new boot default.

The retained Debian Mesa RadeonSI/X11 candidate was resubmitted as
`mesa-radeonsi-x11-reuse-20261119-001`. Its prepared 25.0.7 source and the
Polaris big-endian patch series are available in our source and build trees;
the unavailable separate Mesa 26 contributor bundle is not a prerequisite for
attempting this candidate. The build is pending and is not evidence of an
installed driver, accelerated X or working E compositing. Preserve the current
board desktop until a recoverable physical test can validate those steps.

That attempt reached Meson and failed to link `-lelf`: the existing
`libelf-dev` output was not requested because Debian's architecture filter
excluded powerpcspe. The candidate packaging now adds powerpcspe to that
filter; the patch was checked against the retained Debian source and the
changed candidate was submitted as `mesa-radeonsi-libelf-20261119-002`.
Its result is pending.

The `mesa-radeonsi-libelf-20261119-002` full build succeeded as
`25.0.7-2+deb13u1+spe3`; its runtime and development Debian outputs were
retained, and `libgl1-mesa-dri` contains `radeonsi_dri.so`. The five runtime
packages were installed on the A1222 after an APT simulation; the previous
`spe1` packages are staged on the board for rollback. A timed glamor test
reported the AMD RX 550 RadeonSI/ACO renderer and glamor initialization, but
Xorg then reported stack smashing and the kernel recorded a GPU VM fault.
The software Xorg/session configuration was restored, and Enlightenment and
SSH returned. Hardware compositing remains unvalidated. Test logs are in
`/opt/tabor-mesa-spe3-stage-20261119` on the board.

A bounded stack-protector diagnostic localized the subsequent Xorg abort to
`aco::select_program`, in the RadeonSI shader-compilation path. The exact
`14.2.0+spe5` SDK used for the package fails Richard Gibbs' PR116997 ACO
bit-field regression: `-O2` and `-O3` produce `0x0026` where the correct
big-endian operand flags are `0x6400`. With
`-fno-tree-slp-vectorize`, both his integer fixture and the C++ ACO operand
fixture produce the expected values. This confirms a compiler defect relevant
to ACO, but does not by itself prove it caused the stack corruption or GPU fault.
Candidate `mesa-radeonsi-noslp-20261119-001` rebuilds the Debian Mesa source
with that temporary mitigation; Derf's actual GCC fix still needs separate
SDK integration and qualification. During the diagnostic the GPU reset
stalled; software-X configuration was restored on disk but the desktop has
not yet recovered. The A1222 requires a reboot or physical power cycle.

The board was power-cycled and the software Enlightenment session returned.
An isolated GCC candidate with Derf's exact PR116997 fix (patch SHA-256
`16ae1a3d65207ee59a6df111bcc9260e33847460f4473ad91368f42bdf56667d`)
passes the six focused C regressions and the C++ ACO operand fixture at `-O2`
under e500v2 QEMU. Its `cc1` SHA-256 is
`ee8a0c4bd0f7414ad4fd251b71be7d31f5bfb734232e3af9c78ea9ef52cd7bfc`;
`cc1plus` SHA-256 is
`5aa369a0d57056020c86b72ff4aab5476f447b2cf8055ca9293437d3a7ee9125`.
This is focused compiler evidence, not a qualified SDK replacement. The
`spe4` Mesa rebuild continues with the tested temporary SLP mitigation.

The `spe4` Mesa Debian build subsequently succeeded, and its five runtime
packages were installed after APT simulation and a clean dpkg audit. The
existing software desktop remains running; `spe4` has not yet been tested
with glamor or E compositing. Preserve the board's active user transfers when
scheduling the next recoverable graphics test.

The [Chromium APT producer candidates](chromium-apt-producers.json) map the
side-container's reported dependency names to source packages and indicate
which are in the existing pinned plan. APT's “not going to be installed”
does not prove a package is absent: resolve coinstallation, alternatives and
versions before declaring a producer missing. Sources outside the plan still
need authenticated intake; this inventory is not an automatically running
dependency queue.

The Chromium producer recheck is building `mbedtls` and will re-audit blocked
consumers after a successful output. LLVM's Sphinx, MyST and Pexpect are
build-host tools: Debian APT simulated their native installation successfully.
The narrowly scoped `llvm19-native-doc-tools-20261119.patch` and its
dependency-aware follow-on `chromium-native-tools-20261119-001` are queued;
other LLVM/Rust and Chromium blockers are not resolved by this metadata fix.
