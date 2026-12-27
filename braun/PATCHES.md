# Braun Dual-Camera Patches for OPPO A11x (PCHM30 / SM6125)

Based on upstream [`denialwm/phonewave`](https://github.com/denialwm/phonewave) (`services/camera/braun`, commit `acd0cfc`).
Full unified diff against upstream is saved in [`pchm30-dual-camera.patch`](pchm30-dual-camera.patch).

## Fixes Included

1. **Shared CSIPHY0 MIPI Mux (`src/device.rs`)**:
   - On OPPO A11x (`SM6125`), both the rear 8MP sensor (`hi846`) and front 16MP sensor (`s5k3p9sp`) share `msm_csiphy0`.
   - Before enabling the active sensor link, `braun` disables links from all other `ENT_F_CAM_SENSOR` entities to `&camera.phy` so switching between front and rear cameras never hits `-EBUSY`.
2. **Qualcomm CAMSS `msm_ispif0` Pipeline (`src/device.rs`)**:
   - Auto-detects `msm_ispif0` in the Media Controller graph (present on SM6125 / Trinket CAMSS).
   - Routes `sensor -> msm_csiphyX -> msm_csid0 -> msm_ispif0 -> msm_vfe0_rdi0` and configures pad formats on `msm_ispif0` pads `0` and `1` when present, while preserving direct `csid -> rdi` routing on newer SoCs without ISPIF.
3. **Immutable Media Link Handling (`src/media.rs`)**:
   - Tracks `Pad.index` and checks `MEDIA_LNK_FL_IMMUTABLE` (`LNK_FL_IMMUTABLE = 2`) before issuing `MEDIA_IOC_SETUP_LINK`.
   - Prevents kernel `-EINVAL` failures when tearing down or toggling immutable links on SM6125 CAMSS.
4. **Calibration `facing` Override (`src/camera.rs`, `src/profile.rs`)**:
   - Adds optional `facing = "front" | "back"` to `/etc/braun/<sensor>.toml`, automatically setting `camera.mirror = (facing == Facing::Front)`.
5. **ARM64 musl `ioctl` Compatibility (`src/v4l2.rs`)**:
   - Casts `request as _` when calling `libc::ioctl`, fixing cross-compilation to `aarch64-unknown-linux-musl` (`c_int` vs `c_ulong`).
6. **Hynix HI-846 Sensor Profile (`sensors/hi846.toml`)**:
   - Adds `sensors/hi846.toml` (`black = 64`, `white = 1000`, linear analogue gain `(code + 16) / 16`, `max_gain = 16`).

## Deployment on PCHM30

```bash
# Install binaries & configs (or unpack braun-pchm30-aarch64-musl.tar.gz from Release)
install -m 0755 braun /usr/bin/braun
install -m 0755 braunctl /usr/bin/braunctl
install -D -m 0644 sensors/hi846.toml /usr/share/braun/sensors/hi846.toml
install -D -m 0644 pchm30-calibration/hi846.toml /etc/braun/hi846.toml
install -D -m 0644 pchm30-calibration/s5k3p9sp.toml /etc/braun/s5k3p9sp.toml
systemctl restart braun.service

# Verify both cameras
braunctl list
braunctl shot hi846 /tmp/rear.jpg
braunctl shot s5k3p9sp /tmp/front.jpg
```
