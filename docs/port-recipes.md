# Port recipes: documented precedent, revalidated on Trixie SPE

Most failures on a Debian powerpcspe cross build have already been solved by
someone, for an older Tabor image, for the X5000/ppc32 community, or in newer
Debian. This catalog records each trick once: how the failure shows up, the
fix, where the human precedent lives, and which packages it has been applied
to. The patches themselves stay in the toolchain repository
(`amigaos-toolchain_patch` / `tabor-spe-toolchain`, `patches/<source>/`); the
machine-readable copy is `profiles/port-recipes.json`.

Linux is Linux: the same few tricks recur across packages. Add a package to an
existing recipe before creating a new one.

## Where to look first, in order

1. **Uncle Bob**, the Debian 8 powerpcspe Tabor image
   (`Tabor_debian_8_powerpcspe_5.img`, partition 2 at offset 83968*512):
   what shipped for SPE and with which dependencies
   (`debugfs -R "cat /var/lib/dpkg/status"`).
2. **X5000 mirror**, R730 `/srv/data3/x5000-mirror/`: kernels, the
   UXP-family browsers (SeaLion, Basilisk, BrassMonkey) and their published
   mozconfigs.
3. **Debian ports powerpc**, `/srv/data3/x5000-mirror/debian-ports/`: the
   `Packages-powerpc` index shows what builds on ppc32 today. Ports-only
   source patches (`unreleased`) exist for only a few sources (llvm, ghc,
   mozjs102, mesa-amber, firmware). Everything else is stock sid source, so
   the recipe lives in sid's `debian/changelog` and `debian/control`.
   Fetched sources go in `debian-ports/src/`.
4. Only then write a new fix, and add it here.

## Recipes

### symbols-powerpc-alias
- **Signature:** `dpkg-gensymbols: error: some symbols or patterns disappeared`,
  with `#MISSING:` lines whose qualifier lists `!powerpc` (32-bit LFS/time64
  unsuffixed symbols).
- **Fix:** wherever a symbols-file arch qualifier names `powerpc`, add
  `powerpcspe`. It has the same 32-bit big-endian LFS ABI.
- **Precedent:** Debian's own exclusion lists for powerpc.
- **Applied:** mpg123 +spe3 (libmpg123, libsyn123).
- **Todo:** generate it automatically, like `scripts/make-powerpcspe-alias-patch.py`
  does for control files.

### control-powerpc-exclusion-alias
- **Signature:** an unsatisfiable `:powerpcspe` dependency that Debian excludes
  with `[!powerpc]`.
- **Fix:** `scripts/make-powerpcspe-alias-patch.py` (`--like ppc64` where the
  list names ppc64).
- **Applied:** ffmpeg (pocketsphinx), bluez.

### native-build-tool
- **Signature:** the solver wants `<tool>:powerpcspe` for a program that only
  runs on the build machine (Architecture: all without Multi-Arch: foreign,
  or arch-any without M-A). A typical symptom is a target `python3`
  conflicting with the native one.
- **Fix:** qualify the build dependency as `:native`.
- **Precedent:** xfconf (first case in this factory); native ports builds
  never hit it.
- **Applied:** ffmpeg (`cleancss`, `tree`), xfconf, libxfce4ui and mousepad
  (`xfce4-dev-tools`), libxml-parser-perl (Devel::CheckLib), lxml (cython3,
  docs modules), firefox-esr (rustc/cargo/cbindgen/clang).

### drop-glade
- **Signature:** intake chain `X -> glade (libgladeui-dev) -> webkit2gtk`.
- **Fix:** turn off the Glade catalog or module: a meson/configure switch
  plus removing `libgladeui-dev`, or a build profile when it is a separate
  binary package.
- **Precedent:** sid dropped Glade for exactly these packages:
  gtksourceview4 4.8.4-7 ("Stop building glade catalog support"),
  libxfce4ui 4.20.2-1 ("Stop building libxfce4ui-glade since glade is
  unmaintained"). Ports powerpc has no glade at all.
- **Applied:** gtksourceview4 +spe1, libxfce4ui +spe2
  (`pkg.libxfce4ui.noglade`).

### break-cycle-optional-loader
- **Signature:** a producer-intake cycle through an optional plugin or loader
  (`ffmpeg -> libcaca -> imlib2 -> libheif -> ffmpeg`).
- **Fix:** disable the optional loader in the member whose library ABI does
  not use it. Record completion debt for a later full pass.
- **Precedent:** Uncle Bob's libcaca0 0.99.beta19 has no imlib2 dependency.
  Ports builds the full chain because its native bootstrap broke the cycle
  long ago.
- **Applied:** libcaca +spe1 (`--disable-imlib2`).

### bindgen-cxx-headers
- **Signature:** `fatal error: 'version' file not found` (or any libstdc++
  header) from bindgen/libclang.
- **Fix:** clang has no gnuspe triple. Use `--target=powerpc-linux-gnu -mspe`
  plus `-isystem` for each directory in the SPE g++ search path
  (`echo | $CXX -xc++ -E -v -`).
- **Preflight:** parse `<version>`, `<atomic>`, `<string>` with those flags
  in the SeaLion root (seconds, not hours).
- **Applied:** firefox-esr +spe8 and later.

### no-altivec-on-spe
- **Signature:** `-maltivec` rejected with SPE, or AltiVec SIMD enabled for
  any `ppc` target.
- **Fix:** gate the AltiVec/VMX paths off for powerpcspe.
- **Applied:** firefox-esr bundled pixman (0006) and libjpeg-turbo (0008).

### gcc14-spe-ice-vector
- **Signature:** a GCC 14 internal compiler error (segfault) on
  vector-extension or generated shader code at `-O1`/`-O2`.
- **Fix:** use the scalar or portable path, or `-O0` for the one unit.
  Toolchain debt: reduce the ICE and fix it.
- **Applied:** firefox-esr swgl `-O0` (0004), skcms `SKCMS_PORTABLE` (0007).

### no-atomic64
- **Signature:** Rust or C code assuming native 64-bit atomics.
- **Fix:** an exact locked fallback or a no-op backend.
- **Applied:** firefox-esr wr_malloc_size_of (0002) and wgpu-hal (0003).

### icu-big-endian-data
- **Signature:** a big-endian ICU data step wants a host-built `icupkg`.
- **Fix:** use the build machine's `icupkg` (`icu-devtools:native`). UXP
  stages an explicit `icudt*b.dat`.
- **Applied:** firefox-esr 0005, SeaLion runner.

### uxp-gtk3-no-npapi
- **Signature:** an undefined weak `atk_bridge_adaptor_init` under `-z defs`,
  or package-manifest errors for `plugin-container`/`libmozgtk.so`.
- **Fix:** link `atk-bridge-2.0` explicitly, and guard those manifest
  entries with `MOZ_ENABLE_NPAPI`.
- **Precedent:** X5000 SeaLion and Basilisk ship GTK2 builds, which never
  take this path.
- **Applied:** SeaLion 34.3 (R730 `x5000-mirror/builds/sealion-34.3-spe/`).

### xptcall-ppc32-isindirect
- **Signature:** `IsPtrData` / `ptr` missing in `xptcinvoke_ppc_linux.cpp`.
- **Fix:** `IsIndirect()` / `&s->val`. The asm and `__NO_FPRS__` paths match
  UXP's, which runs on the A1222 in SeaLion.
- **Applied:** firefox-esr +spe15 (0009).

### linker-build-id
- **Signature:** `dh_strip`/`-dbg` packaging cannot find a BuildID.
- **Fix:** `-Wl,--build-id`, because the SPE GCC does not enable it by default.
  Toolchain debt: make it the default.
- **Applied:** openjdk-21 +spe3.

### stale-prepared-source
- **Signature:** `Prepared source patch/version differs`.
- **Fix:** not a code bug. The run used an older `prepare/prepared-sources.json`
  than the registry spec. Resume with the newest prepare map.
- **Applied:** E-Jamz r05/r06 (mpg123 +spe2 map vs +spe3 spec).
