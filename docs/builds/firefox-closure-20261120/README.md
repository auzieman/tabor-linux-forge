# Firefox ESR build closure — 2026-11-20

Same method and inputs as `../app-closure-20261120/` (published board archive
plus overlays, Debian snapshot `20261102T220000Z`), with `firefox-esr` as the
only target. firefox-esr is not yet in the builder inventory or a source lock.

**675 sources, of which 674 are already in the workstation-app closure.** Firefox
adds no new producer stack of its own; it rides the same GTK/audio/Mesa front.
NSS, NSPR, cbindgen, dbus-glib, libevent and ICU are already satisfied.

| Requirement | Pulled through | Note |
|---|---|---|
| gtk+3.0 | firefox-esr directly | shared GTK front |
| pulseaudio | firefox-esr directly | shared audio front |
| llvm-toolchain-19 (`libllvm19`) | Mesa, via libepoxy/libva | target LLVM is what Mesa's software GL needs |
| rustc (`libstd-rust-dev:powerpcspe`) | rust-rav1e | `tabor-rust-spe-cross` provides the SPE std under another name; needs a registry mapping |
| nodejs | firefox-esr | Debian's Build-Depends lacks `:native`; a cross-role override should take amd64 nodejs |
| 310 `rust-*` crates | librsvg (cargo-c), rav1e | arch-specific `librust-*-dev` |

The closure was cut at the 120-round limit in the Rust crate tail.
