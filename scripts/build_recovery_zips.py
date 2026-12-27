#!/usr/bin/env python3
"""Build PCHM30 Recovery flashable switcher ZIPs for Debian 13 (6.12) and Denial 0.7.5 (6.12)."""

from __future__ import annotations

import argparse
import os
import zipfile
from pathlib import Path

DEBIAN_UPDATE_BINARY = r'''#!/sbin/sh
OUTFD="$2"
ZIPFILE="$3"

ui_print() {
  if [ -n "$OUTFD" ] && [ -e "/proc/self/fd/$OUTFD" ]; then
    echo "ui_print $1" > "/proc/self/fd/$OUTFD"
    echo "ui_print" > "/proc/self/fd/$OUTFD"
  else
    echo "$1"
  fi
}

ui_print "======================================================"
ui_print " PCHM30 切换启动至原生 Debian 13 (Trixie) + Linux 6.12"
ui_print "======================================================"

[ -d /data/debian ] || mount /data 2>/dev/null || true
if [ ! -f /data/debian/debian-pchm30.img ]; then
  ui_print "[ERROR] 未找到 /data/debian/debian-pchm30.img！"
  ui_print "请先将 Debian 13 镜像部署到 /data/debian/debian-pchm30.img"
  exit 1
fi

BOOTDEV="/dev/block/bootdevice/by-name/boot"
[ -e "$BOOTDEV" ] || BOOTDEV="/dev/block/by-name/boot"
[ -e "$BOOTDEV" ] || BOOTDEV="/dev/block/sde11"
if [ ! -e "$BOOTDEV" ]; then
  ui_print "[ERROR] 无法定位 boot 分区！"
  exit 1
fi

# Safely preserve stock 4.14 boot backup if not already backed up
BKDIR="/data/media/0/PCHM30_Backup"
mkdir -p "$BKDIR" 2>/dev/null || true
if [ ! -f "$BKDIR/stock-4.14-boot.img" ]; then
  ui_print "- 正在备份当前 boot 分区 -> /sdcard/PCHM30_Backup/stock-4.14-boot.img"
  dd if="$BOOTDEV" of="$BKDIR/stock-4.14-boot.img" bs=4194304 2>/dev/null || dd if="$BOOTDEV" of="$BKDIR/stock-4.14-boot.img" bs=4096
fi

ui_print "- 正在解压并刷入 Debian 13 专用 6.12.122 引导镜像 (含 nokmem 防重启修复)..."
TMPBOOT="/tmp/boot-debian.img"
unzip -p "$ZIPFILE" boot-debian.img > "$TMPBOOT"
if [ ! -s "$TMPBOOT" ]; then
  ui_print "[ERROR] 解压 boot-debian.img 失败！"
  exit 1
fi

dd if="$TMPBOOT" of="$BOOTDEV" bs=4194304 2>/dev/null || dd if="$TMPBOOT" of="$BOOTDEV" bs=4096
sync
rm -f "$TMPBOOT"

ui_print "- 切换成功！重启手机即可直接进入原生 Debian 13 中文桌面（解锁 PIN：1234）。"
ui_print "- 想回到 ColorOS 17：在 Debian 桌面点「重启回 ColorOS 17」或在 Recovery 还原 /sdcard/PCHM30_Backup/stock-4.14-boot.img。"
exit 0
'''

DENIAL_UPDATE_BINARY = r'''#!/sbin/sh
OUTFD="$2"
ZIPFILE="$3"
ui_print() {
  if [ -n "$OUTFD" ] && [ -e "/proc/self/fd/$OUTFD" ]; then
    echo "ui_print $1" > "/proc/self/fd/$OUTFD"
    echo "ui_print" > "/proc/self/fd/$OUTFD"
  else
    echo "$1"
  fi
}
ui_print "========================================================"
ui_print " PCHM30 切换启动至原生 Denial 0.7.5 + Droidloom (Linux 6.12)"
ui_print "========================================================"
[ -d /data/debian ] || mount /data 2>/dev/null || true
if [ ! -f /data/debian/debian-pchm30.img ]; then
  ui_print "[ERROR] 未找到 /data/debian/debian-pchm30.img！"
  exit 1
fi
BOOTDEV="/dev/block/bootdevice/by-name/boot"
[ -e "$BOOTDEV" ] || BOOTDEV="/dev/block/by-name/boot"
[ -e "$BOOTDEV" ] || BOOTDEV="/dev/block/sde11"
BKDIR="/data/media/0/PCHM30_Backup"
mkdir -p "$BKDIR" 2>/dev/null || true
if [ ! -f "$BKDIR/stock-4.14-boot.img" ]; then
  dd if="$BOOTDEV" of="$BKDIR/stock-4.14-boot.img" bs=4194304 2>/dev/null || dd if="$BOOTDEV" of="$BKDIR/stock-4.14-boot.img" bs=4096
fi
TMPBOOT="/tmp/boot-denial.img"
unzip -p "$ZIPFILE" boot-denial.img > "$TMPBOOT"
dd if="$TMPBOOT" of="$BOOTDEV" bs=4194304 2>/dev/null || dd if="$TMPBOOT" of="$BOOTDEV" bs=4096
sync
rm -f "$TMPBOOT"
ui_print "- 切换成功！重启即进入 Denial 0.7.5 + Droidloom 移动端系统。"
exit 0
'''


def build_zip(boot_img: Path, out_zip: Path, update_binary: str, boot_member: str) -> None:
    tmp_zip = out_zip.with_suffix(".zip.tmp")
    with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zi1 = zipfile.ZipInfo("META-INF/com/google/android/update-binary")
        zi1.compress_type = zipfile.ZIP_DEFLATED
        zi1.external_attr = 0o755 << 16
        zf.writestr(zi1, update_binary.replace("\r\n", "\n").encode("utf-8"))

        zi2 = zipfile.ZipInfo("META-INF/com/google/android/updater-script")
        zi2.compress_type = zipfile.ZIP_DEFLATED
        zi2.external_attr = 0o644 << 16
        zf.writestr(zi2, b"#MAGISK\n")

        zf.write(boot_img, boot_member)

    with zipfile.ZipFile(tmp_zip, "r") as zchk:
        assert zchk.testzip() is None, f"Corrupt zip generated: {tmp_zip}"
    os.replace(tmp_zip, out_zip)
    print(f"[OK] Built {out_zip} ({out_zip.stat().st_size:,} bytes) embedding {boot_member} ({boot_img.stat().st_size:,} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build PCHM30 Debian/Denial 6.12 Recovery switcher ZIPs")
    parser.add_argument("--boot", type=Path, required=True, help="Path to verified Linux 6.12.122 boot.img")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory for Recovery ZIPs")
    parser.add_argument("--target", choices=["all", "debian", "denial"], default="all")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.target in ("all", "debian"):
        build_zip(
            args.boot,
            args.out_dir / "PCHM30-Switch-To-Debian13-Recovery.zip",
            DEBIAN_UPDATE_BINARY,
            "boot-debian.img",
        )
    if args.target in ("all", "denial"):
        build_zip(
            args.boot,
            args.out_dir / "PCHM30-Switch-To-Denial-6.12-Recovery.zip",
            DENIAL_UPDATE_BINARY,
            "boot-denial.img",
        )


if __name__ == "__main__":
    main()
