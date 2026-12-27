# OPPO A11x (PCHM30 / SM6125) — Native Debian 13 & Denial 0.7.5 (Linux 6.12)

Independent mainline Linux 6.12 repository for **OPPO A11x (`PCHM30` / `OP4A54`, Qualcomm SM6125 Snapdragon 665)**, supporting two native ARM64 Linux mobile systems with **non-destructive dual-boot alongside Android (ColorOS 17)** via `/data/debian/debian-pchm30.img`:

1. **Debian 13 (Trixie) ARM64 + Phosh** — Native Debian mobile Wayland desktop (`phoc` / `phosh`) with Mesa Freedreno Adreno 610 acceleration and full Chinese localization.
2. **Denial 0.7.5 + Phonewave + Droidloom** — Official Denial mobile glassmorphism compositor (`deniald` + embedded Flutter Engine + `DENIAL_SHELL_PROFILE=mobile`), Phonewave native mobile services, patched dual-camera **`braun`** daemon, and Droidloom Android container support (`CONFIG_NF_TABLES` + `DRIVER_SYNCOBJ_TIMELINE`).

---

## Hardware Support Status (Linux `6.12.122-pchm30-debian-6.12`)

| Subsystem | Hardware | Status & Implementation |
| --- | --- | --- |
| **SoC / Storage** | Qualcomm SM6125 + SKhynix UFS | Working (`ufshc`, Hibern8 safely disabled in initramfs) |
| **Display** | BOE 720×1600@60Hz DSI Panel (`NT36525B`) | Working (`kernel/drivers/panel-oppo-nt36525b-boe.c`) |
| **GPU** | Adreno 610 (MSM DRM + Mesa Freedreno/Turnip) | Working (`DRIVER_SYNCOBJ_TIMELINE` enabled, `TU_DEBUG=gmem,noubwc`, `FD_MESA_DEBUG=noubwc`) |
| **Touchscreen** | Novatek `NT36525B` SPI TDDI | Working (`kernel/drivers/touch-oppo-nt36525b-spi.c` + `FW_NF_NT36525B_BOE.bin`) |
| **Cameras (Dual)** | Rear 8MP Hynix `HI-846` + Front 16MP Samsung `S5K3P9SP` | Working via patched **`braun`** (`braun/`, shared `msm_csiphy0` mux + `msm_ispif0` + immutable link fix) + `kernel/drivers/pchm30_s5k3p9sp.c` |
| **Wi-Fi** | Qualcomm WCN3990 (`ath10k_snoc`) | Working (2.4G / 5G dual-band, `firmware-5.bin`) |
| **Audio** | Dual AW87339 Stereo Speakers + 3.5mm Jack + Mic | Working (`kernel/drivers/aw87339-oppo-pa.c`, PipeWire + ALSA UCM2) |
| **Battery / Power** | PMI632 Charger & Fuel Gauge | Working (`kernel/drivers/power-oppo-pmi632-battery.c`) |
| **Vibrator / Haptics** | PMI632 LDO Vibrator | Working (`kernel/drivers/vibrator-oppo-pmi632-ldo.c` + `hapticd`) |
| **USB Networking** | DWC3 USB Gadget (NCM / RNDIS) | Working (`172.16.42.1`, driverless SSH on Windows/Linux/macOS) |
| **Stability Fixes** | Kernel Cmdline | `cgroup.memory=nokmem,nosocket` (eliminates `cleanup_net` 61s reboot panic) + `initcall_blacklist=eth_driver_init` |

---

## Repository Structure

```text
.
├── .github/workflows/
│   └── pchm30-debian-612.yml       # Cloud CI: ACK android16-6.12-lts kernel + Debian 13 rootfs builder
├── kernel/
│   ├── dts/sm6125-oppo-pchm30.dts  # Mainline Linux 6.12 Device Tree for OPPO A11x (PCHM30)
│   ├── drivers/                    # Custom PCHM30 panel, touch, S5K3P9SP sensor, AW87339 PA, battery, vibrator
│   ├── pchm30_612_gki.fragment     # SM6125 built-in GKI 6.12 kernel configuration
│   └── pchm30_debian_612.fragment  # Debian / systemd / USB gadget / nftables (Droidloom) fragment
├── debian/
│   ├── firmware/                   # NT36525B touch firmware & WCN3990 ath10k firmware-5.bin
│   ├── initramfs/init              # Loop-mounts /data/debian/debian-pchm30.img + USB rescue shell
│   └── scripts/                    # build_rootfs.sh (Debian 13 Trixie + Phosh) & pack_boot_v1.py
├── denial/
│   ├── etc/                        # denial.service, session.conf, outputs.conf (1.75x), hapticd config
│   ├── home/debian/.config/        # Denial glass theme settings.json, denia-home layout, foot terminal
│   └── scripts/
│       └── install_denial_on_debian.sh  # Reproducible Denial 0.7.5 + PCHM30 tuning installer
├── braun/                          # Patched Phonewave braun Rust camera daemon (dual-camera SM6125 fix)
│   ├── src/                        # Shared CSIPHY0 mux, msm_ispif0 routing, immutable link & facing fixes
│   ├── sensors/hi846.toml          # Hynix HI-846 gain/black-level profile
│   ├── pchm30-calibration/         # /etc/braun/{hi846,s5k3p9sp}.toml
│   ├── pchm30-dual-camera.patch    # Unified diff against upstream denialwm/phonewave@acd0cfc
│   └── PATCHES.md                  # Detailed technical notes & deployment commands
├── scripts/
│   ├── build_recovery_zips.py      # Builds Recovery switcher ZIPs for Debian 13 & Denial 0.7.5
│   └── stage*.py                   # Kernel staging, DRIVER_SYNCOBJ_TIMELINE patch, builtin DTB injector
└── STAGE2_HARDWARE_MAP.md          # PCHM30 hardware register & address map
```

---

## Prebuilt Releases & Flashing Guide

Download the verified binaries from the [**GitHub Releases**](https://github.com/hhsbjbsj/PCHM30-Linux-6.12/releases) page:

- `debian-pchm30.img.zst` (~1.18 GiB) — Verified Debian 13 (Trixie) ARM64 + Phosh ext4 rootfs image (decompresses to ~7 GiB).
- `PCHM30-Debian13-6.12-boot.img` & `PCHM30-Denial-6.12-boot.img` (18.43 MiB, identical verified Linux `6.12.122` boot image with `cgroup.memory=nokmem,nosocket`, `CONFIG_NF_TABLES`, and `DRIVER_SYNCOBJ_TIMELINE`).
- `PCHM30-Switch-To-Debian13-Recovery.zip` — TWRP/PBRP flashable switcher to boot Debian 13 (auto-backs up Android boot to `/sdcard/PCHM30_Backup/stock-4.14-boot.img`).
- `PCHM30-Switch-To-Denial-6.12-Recovery.zip` — TWRP/PBRP flashable switcher to boot Denial 0.7.5 + Droidloom.
- `braun-pchm30-aarch64-musl.tar.gz` — Prebuilt static ARM64 musl `braun` & `braunctl` binaries with PCHM30 dual-camera sensor & calibration configs.

### 1. Deploy Debian 13 Base RootFS (Non-Destructive)

Your existing Android `userdata` (`/data`) must be unencrypted (standard on PCHM30 custom ROMs/ColorOS 17 ports).

```bash
# On PC: decompress rootfs image
zstd -d debian-pchm30.img.zst -o debian-pchm30.img

# Push to phone (in Android with root or in TWRP/PBRP Recovery)
adb shell "mkdir -p /data/debian && chmod 0755 /data/debian"
adb push debian-pchm30.img /data/debian/debian-pchm30.img
```

### 2. Boot Debian 13 (Linux 6.12.122)

- **Via Recovery (recommended)**: Flash `PCHM30-Switch-To-Debian13-Recovery.zip` in TWRP/PBRP and reboot.
- **Via Fastboot (temporary test or flash)**:
  ```bash
  fastboot boot PCHM30-Debian13-6.12-boot.img
  # or permanent flash:
  fastboot flash boot PCHM30-Debian13-6.12-boot.img && fastboot reboot
  ```
- **Default Login**: Phosh lockscreen PIN `1234` (user `debian`), SSH over USB NCM/RNDIS at `root@172.16.42.1`.

### 3. Upgrade Debian 13 to Denial 0.7.5 + Patched Dual-Camera `braun`

Denial 0.7.5 runs directly on top of the Debian 13 ARM64 rootfs using the same verified Linux `6.12.122` boot image:

```bash
# On the phone (over SSH at root@172.16.42.1)
git clone https://github.com/hhsbjbsj/PCHM30-Linux-6.12.git /opt/pchm30-linux
bash /opt/pchm30-linux/denial/scripts/install_denial_on_debian.sh

# Install prebuilt patched braun + braunctl (fixes rear HI-846 + front S5K3P9SP)
tar -xzf braun-pchm30-aarch64-musl.tar.gz -C /tmp/braun-pkg
bash /tmp/braun-pkg/install.sh

# Test both cameras
braunctl list
braunctl shot hi846 /tmp/rear.jpg
braunctl shot s5k3p9sp /tmp/front.jpg
```

### 4. Switch Back to Android (ColorOS 17)

- Tap **「重启回 ColorOS 17」** on the Linux desktop, **or**
- Flash `/sdcard/PCHM30_Backup/stock-4.14-boot.img` to the `boot` partition in Recovery / Fastboot.

---

## Building From Source

### Kernel & Debian RootFS (GitHub Actions)
Trigger the **PCHM30 Native Debian 13 / Denial 0.7.5 (ARM64) + Linux 6.12 Build** workflow (`workflow_dispatch`) to compile the ACK `android16-6.12-lts` kernel with PCHM30 DTS/drivers and build a fresh `debian-pchm30.img.zst` rootfs.

### Patched `braun` Camera Daemon (Cross-Compile for ARM64 musl)
```bash
cd braun
./build-aarch64.sh
# Outputs: target/aarch64-unknown-linux-musl/release/{braun,braunctl}
```

---

## Credits

- **Linux Kernel Base**: Google Android Common Kernel (`android16-6.12-lts`) & `sm6125-mainline` community
- **Denial & Phonewave (`braun`)**: [`denialwm/phonewave`](https://github.com/denialwm/phonewave) & Denial Project
- **Architecture Inspiration**: [`Giovix64/googlebook-nabu`](https://github.com/Giovix64/googlebook-nabu)
