#!/usr/bin/env bash
set -euo pipefail

# Install and configure Denial 0.7.5 + mobile UI tuning + patched braun calibration
# on top of the PCHM30 Debian 13 (Trixie) ARM64 rootfs.
# Run as root on the OPPO A11x (PCHM30) inside Debian 13 (Linux 6.12.122).

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
DENIAL_DIR="$REPO_ROOT/denial"
BRAUN_DIR="$REPO_ROOT/braun"

if [ "$(id -u)" -ne 0 ]; then
    echo "Please run as root." >&2
    exit 1
fi

echo "=== 1. Add Denial signed APT repository (Debian Trixie ARM64) ==="
mkdir -p /etc/apt/keyrings
curl -fsSL https://packages.denialwm.org/denial-repo-key.asc -o /etc/apt/keyrings/denial.asc
chmod 0644 /etc/apt/keyrings/denial.asc
cat > /etc/apt/sources.list.d/denial.sources <<'SRC'
Types: deb
URIs: https://packages.denialwm.org/apt
Suites: trixie
Components: main
Signed-By: /etc/apt/keyrings/denial.asc
SRC

echo "=== 2. Install denial + denial-flutter-engine + foot + rtkit + systemd-timesyncd ==="
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends \
    denial denial-flutter-engine foot rtkit kitty systemd-timesyncd

systemctl enable --now systemd-timesyncd 2>/dev/null || true

echo "=== 3. Apply PCHM30 Denial 720x1600 mobile configs & Adreno 610 workarounds ==="
install -D -m 0644 "$DENIAL_DIR/etc/denial/session.conf" /etc/denial/session.conf
install -D -m 0644 "$DENIAL_DIR/etc/denial/outputs.conf" /etc/denial/outputs.conf
install -D -m 0644 "$DENIAL_DIR/etc/systemd/system/denial.service" /etc/systemd/system/denial.service
install -D -m 0644 "$DENIAL_DIR/etc/systemd/system/denial.service.d/user.conf" /etc/systemd/system/denial.service.d/user.conf
install -D -m 0644 "$DENIAL_DIR/etc/hapticd/config.json" /etc/hapticd/config.json

install -d -m 0755 /home/debian/.config/denial /home/debian/.config/denia-home /home/debian/.config/foot
install -m 0644 "$DENIAL_DIR/home/debian/.config/denial/settings.json" /home/debian/.config/denial/settings.json
install -m 0644 "$DENIAL_DIR/home/debian/.config/denia-home/layout.json" /home/debian/.config/denia-home/layout.json
install -m 0644 "$DENIAL_DIR/home/debian/.config/foot/foot.ini" /home/debian/.config/foot/foot.ini
chown -R debian:debian /home/debian/.config/denial /home/debian/.config/denia-home /home/debian/.config/foot

# Prevent GTK4 / Adreno 610 UBWC corruption
grep -q '^GSK_RENDERER=' /etc/environment 2>/dev/null || echo 'GSK_RENDERER=cairo' >> /etc/environment

# Wrap kitty & kgx (GNOME Console) to avoid Adreno 610 OpenGL DMA-BUF glitches
if [ -x /usr/bin/kitty ] && [ ! -x /usr/bin/kitty.real ]; then
    mv /usr/bin/kitty /usr/bin/kitty.real
    cat > /usr/bin/kitty <<'EOF'
#!/bin/sh
export LIBGL_ALWAYS_SOFTWARE=1
export MESA_LOADER_DRIVER_OVERRIDE=llvmpipe
exec /usr/bin/kitty.real "$@"
EOF
    chmod 0755 /usr/bin/kitty
fi

if [ -x /usr/bin/kgx ] && [ ! -x /usr/bin/kgx.real ]; then
    mv /usr/bin/kgx /usr/bin/kgx.real
    cat > /usr/bin/kgx <<'EOF'
#!/bin/sh
export GDK_BACKEND=wayland
export GSK_RENDERER=cairo
export LIBGL_ALWAYS_SOFTWARE=1
export MESA_LOADER_DRIVER_OVERRIDE=llvmpipe
exec /usr/bin/kgx.real "$@"
EOF
    chmod 0755 /usr/bin/kgx
fi

echo "=== 4. Install PCHM30 dual-camera braun sensor & calibration profiles ==="
install -D -m 0644 "$BRAUN_DIR/sensors/hi846.toml" /usr/share/braun/sensors/hi846.toml
install -D -m 0644 "$BRAUN_DIR/pchm30-calibration/hi846.toml" /etc/braun/hi846.toml
install -D -m 0644 "$BRAUN_DIR/pchm30-calibration/s5k3p9sp.toml" /etc/braun/s5k3p9sp.toml

getent passwd braun >/dev/null || useradd -r -s /usr/sbin/nologin -G video braun
usermod -aG video,render braun 2>/dev/null || true
usermod -aG braun debian 2>/dev/null || true

echo "=== 5. Switch default graphical session from Phosh to Denial ==="
systemctl stop phosh.service 2>/dev/null || true
systemctl disable phosh.service 2>/dev/null || true
systemctl disable getty@tty1.service 2>/dev/null || true
systemctl daemon-reload
systemctl enable denial.service

echo ""
echo "Denial 0.7.5 base installation complete!"
echo "Next steps:"
echo "  1. Install the patched dual-camera braun/braunctl binaries (from braun-pchm30-aarch64-musl.tar.gz or build from braun/)."
echo "  2. Start Denial immediately with: chvt 1 && systemctl start denial.service"
echo "  3. Optional: install Phonewave mobile apps & Droidloom from denialwm packages."
