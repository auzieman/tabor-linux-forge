# AlpinEifyd wallpapers for the Tabor demo

This source package contains only the two CC0 SVGs and LICENSE from
`AlpinEifyd` commit `c620268cb74937de63631f9d5b42c5ce4670bc42`,
`aports/alpine-spin-wallpapers/`. It is a Debian `Architecture: all` data
package, built with `dpkg-buildpackage -A -us -uc` on the R730. Installation
adds wallpaper choices; it does not change E's current background.

Source SHA-256:

| File | SHA-256 |
| --- | --- |
| `LICENSE` | `8c3a74af2b4d7d3f13c07609484432f058f1945d6518f626da389c89804e4900` |
| `alpine-midnight.svg` | `07049445ffb6285a74f3abf92ed15758803349bafe56e5607354b68559d73d6b` |
| `alpine-violet.svg` | `59b764ced2c7e9a1787ad59d762e6e71390c1bd1895c4027719c4e044275096a` |

The originating APKBUILD had SHA-256
`32fc422d066fbf38952b2bee9a18976fd8971a7902cb1a7602e83adfa3f9cc66`.
The resulting `.deb` and build receipt must be retained before an installed
system or demo is described as repeatable.

The R730-built `alpine-spin-wallpapers_20260919+tabor1_all.deb` has SHA-256
`7e3dd5803efc76e53b7f350f1813c33e85d898bcc49755f49e2ef5bb690fd1ad`.
It was installed on the physical A1222 with APT; the two installed SVG hashes
match this source package. This package alone does not qualify the whole image.
