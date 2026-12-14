#!/bin/sh
# Run inside the installed QEMU guest, then on the A1222. No installation occurs.
set -u
export LC_ALL=C
failed=0
check() {
    label=$1
    shift
    if "$@"; then
        printf 'PASS: %s\n' "$label"
    else
        printf 'FAIL: %s\n' "$label" >&2
        failed=1
    fi
}
if [ "$(id -u)" != 0 ]; then
    printf '%s\n' 'Run as root inside the installed target, not against the build host.' >&2
    exit 2
fi
if [ "$(dpkg --print-architecture)" != powerpcspe ]; then
    printf '%s\n' 'Expected an installed powerpcspe target.' >&2
    exit 2
fi
check 'bash executes' bash -c 'test "$((21 * 2))" = 42'
# dpkg --audit can return success while printing problems; require empty output.
check 'dpkg has no incomplete package states' sh -c 'report=$(dpkg --audit 2>&1) && test -z "$report" || { printf "%s\n" "$report"; exit 1; }'
check 'apt dependencies are consistent' apt-get check
for package in libpam-runtime libpam-modules libpam-modules-bin passwd login; do
    check "$package is configured" sh -c 'test "$(dpkg-query -W -f="\${Status}" "$1")" = "install ok installed"' sh "$package"
done
check 'console PAM service configuration exists' test -s /etc/pam.d/login
check 'SSH PAM service configuration exists' test -s /etc/pam.d/sshd
check 'root is mounted writable' sh -c 'findmnt -rn -o OPTIONS / | tr , "\n" | grep -qx rw'
check 'device manager is active' systemctl is-active systemd-udevd.service
check 'SSH configuration and host keys validate' /usr/sbin/sshd -t
check 'SSH service is active' systemctl is-active ssh.service
check 'network interfaces can be inspected' ip -brief address
check 'a default route is configured' sh -c 'test -n "$(ip -4 route show default; ip -6 route show default)"'
printf '%s\n' 'Actual PAM-backed console login, external SSH login, signed apt install/upgrade with maintainer scripts and conffiles, initramfs generation and reboot persistence require separate recorded checks.'
exit "$failed"
