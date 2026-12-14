# Workstation app build-pass candidate — 2026-11-19

This is a reviewable candidate export from the authoritative toolchain working
tree. The six single-source plans are copied under [plans](plans/); each is
bounded to one R730 worker, keeps the normal Debian package features, and uses
the GCC14 SPE policy and Debian dose/sbuild gates. They are **prepared, not
submitted or built**. The [source lock](workstation-app-sources.lock.json) pins
the Geany, GIMP and LibreOffice Debian source files and download URLs. EFL and
Terminology use the toolchain's expanded desktop source lock. The EFL plan names
derf's two-patch series (`ef82c8f1bf2794bde1622ee812a996e08b43f5b625155ed80831e492268dbc72`).

Both Terminology plans use the reviewed Pixman Build-Depends patch at
`patches/terminology/0001-add-pixman-build-dependency.patch` in the toolchain
working tree (SHA-256
`c2e101ad5173db881376cba1f57ce8c109c6cef488d7b9ed6cd5a0c2c1ddbd6d`),
giving both binaries source version `1.14.0-1+spe1`.

The source tree, SDK package, native build root, complete package-pool receipts
and their exact hashes remain in the authoritative toolchain/build-server
records; this candidate is not yet a standalone Docker-replay export. Do not
call it reproducible or publish it until those inputs have been qualified and
included in a reviewed export.

The pinned R730 metadata audits contain no compilation or target execution:

| Source | Audit result | First reported unsatisfied dependency |
| --- | --- | --- |
| Geany 2.0-2 | blocked | `libgtk-3-dev:powerpcspe` |
| GIMP 3.0.4-3+deb13u11 | blocked | `gegl:powerpcspe >= 1:0.4.62` |
| LibreOffice 4:25.2.3-2+deb13u8 | blocked | `g++:powerpcspe >= 4:12` |
| GTK3 3.24.49-3 | blocked | `gir1.2-cairo-1.0-dev:powerpcspe` |
| GCC defaults 1.220 | blocked | `gcc-14-base:powerpcspe >= 14.1.0-4~` |

The app audit receipt is SHA-256
`5a8c8e3e53a715120300df04a15263063bad4328a6cb08fac2f2639ddf45a511`;
the two-producer audit receipt is
`4f1e6b3151d9f755c98f51c12fc71862b35b056086bb0abb4052d1b7c5b4f376`.
Each row reports the first dose failure, not an exhaustive dependency closure.
The Cairo build retained on the server does not contain the required GIR
development binary. GEGL is absent from the current builder source inventory,
so its authenticated source/version and dependencies need intake before a GIMP
build is scheduled. GCC14 is qualified as a cross SDK, but the target
`gcc-14-base`/`g++` Debian producer is not yet available as a package.

Order for the next passes:

1. Resolve the specific full-feature EFL prerequisites, then run only the
   `apps-efl-patched-20261119` plan. Install the reviewed package with APT and
   repeat the physical Xorg test without the diagnostic override.
2. Run the `apps-terminology-data-20261119` native `Architecture: all` pass
   for the exact same source version as the SPE executable, alongside the
   `apps-terminology-20261119` cross pass. APT must resolve and install both
   binaries together before Terminology is called ready; then launch it under
   the patched E session. The previous cross-only build produced
   `terminology_1.14.0-1+spe1_powerpcspe.deb` without its exact
   `terminology-data (= 1.14.0-1+spe1)` dependency. This is a package-split
   completion failure in the build plan, not an application compile failure.
3. Qualify the Cairo GIR output and GTK3, then run the single Geany plan.
4. Pin and qualify GEGL and its prerequisites, then run the GIMP plan.
5. Qualify target GCC14 Debian runtime/default C++ packages and review
   LibreOffice's supported build profiles, then run its plan.

Independent ready producers may be built before the EFL installed-system gate,
but no blocked source is submitted speculatively. Each plan must be submitted
through the toolchain pipeline so its fresh audit, compiler identity, source
hashes and resulting artifact receipts are retained. No app has been installed
or accepted on the A1222 from this exported pass. A separate bounded native
sbuild of the retained patched Terminology source produced the matching data
package and was installed with the retained SPE executable on the board; see
the [physical demo checkpoint](../../docs/builds/demo-desktop-20261119/README.md).
