# Temporary Xorg boot session on A1222

`tabor-x-session.service` starts the verified software Xorg/xterm session on
display `:0`, VT2. It is a temporary boot default while the EFL/E package fix
is built and physically validated. It does not install or enable the
experimental `tabor-e-test.service`.

On the board, install the unit at `/etc/systemd/system/tabor-x-session.service`,
then run `systemctl daemon-reload` and
`systemctl enable --now tabor-x-session.service`. The system default target
must be `graphical.target`. If an existing manual X server owns display `:0`,
stop that session before starting the unit. To revert, run
`systemctl disable --now tabor-x-session.service`; the normal tty1 getty stays
enabled.

This is an installed-system boot setting, not a distribution image acceptance
test. After the EFL/E fix is installed, replace this temporary service only
after an E session passes a physical board test.

## Provisional E login

`tabor-e-session.service` starts Xorg on VT2 and runs E and xterm under the
existing `tabor` account. Install its two executable client scripts in
`/usr/local/libexec/` and the unit in `/etc/systemd/system/`, then run
`systemctl daemon-reload`, `systemctl disable --now tabor-x-session.service`,
and `systemctl enable --now tabor-e-session.service`. The two services conflict
and must not run together. To return to the basic Xorg/xterm session, disable
the E unit and enable/start the X unit.

The E client temporarily uses the diagnostic two-function Ecore X11 override
from `docs/builds/e-physical-xorg-20261119/`. This is **not** the accepted
patched Debian package. The board copy at
`/opt/tabor-e-derf-validation-20261119/ecore-x-format32-override.so` had
SHA-256 `3c8408590aece56989805bca8032815420f24c1f3425ba966fce5403431f3285`.
Remove `LD_PRELOAD` from the client after the pinned EFL package is installed
and its E/Elementary/Terminology retest passes. The board's first `tabor` E
preview reported a missing ConnMan module; after its profile was saved, the
booted session showed the desktop, xterm and Mixer without that warning. The
desktop currently uses the board's dark fire styling. A copy of the laptop's
current wallpaper was staged in the user's background directory, but no
complete cross-version theme import has been validated.

On 2026-11-19 the board rebooted into this service: systemd reported it
enabled/active with zero restarts; Xorg owned display `:0` on VT2, and both
Enlightenment and xterm ran as UID 1000 (`tabor`). The physical X server capture
at `/tmp/tabor-e-after-boot.ppm` had SHA-256
`65499e6e14f80d9f2c149320e0c5fe0d0b76d82885a8fce77a404b3e440a44f2`.

The existing `tabor` account is in the `sudo` group. **Full sudo is pending:**
the board's current signed archive and installed system have no `sudo` package
or binary. Build and install a normal GCC14/powerpcspe Debian `sudo` package
before calling the account's administrative access complete.
