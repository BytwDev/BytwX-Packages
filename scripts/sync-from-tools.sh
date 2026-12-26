#!/usr/bin/env bash
# language: bash · file: scripts/sync-from-tools.sh · target: Linux / Git Bash / GitHub Actions
# ĐỒNG BỘ mã nguồn đã sửa từ BytwX-Tools sang cây đóng gói của BytwX-Packages.
#
# Vì sao cần: BytwX-Tools giữ mã nguồn gốc; BytwX-Packages giữ bản copy để dpkg-buildpackage
# đóng gói. Trước đây copy tay nên dễ lệch (sửa Tools nhưng quên copy sang Packages).
#
# Cách dùng (đứng ở thư mục BytwX-Packages):
#   bash scripts/sync-from-tools.sh ../BytwX-Tools            # chép các file lệch sang packages/
#   bash scripts/sync-from-tools.sh --check ../BytwX-Tools    # chỉ kiểm tra; lệch => exit 1 (CI dùng)
#
# Chỉ đồng bộ các file THỰC SỰ được cài vào .deb (theo debian/install). Không đụng debian/*,
# tests/, data/config (mẫu cấu hình người dùng) hay README.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"

MODE="sync"
if [ "${1:-}" = "--check" ]; then
  MODE="check"
  shift
fi
TOOLS_DIR="${1:-}"
if [ -z "$TOOLS_DIR" ]; then
  echo "Dùng: $0 [--check] <đường-dẫn-BytwX-Tools>" >&2
  exit 2
fi
case "$TOOLS_DIR" in
  /*) : ;;
  *) TOOLS_DIR="$(pwd)/$TOOLS_DIR" ;;
esac
[ -d "$TOOLS_DIR" ] || { echo "[sync] Không thấy thư mục BytwX-Tools: $TOOLS_DIR" >&2; exit 2; }
cd "$REPO_ROOT"

MISMATCH=0
SYNCED=0
CHECKED=0

sync_file() {
  local src_rel="$1" dst_rel="$2" mode="${3:-0644}"
  local src="$TOOLS_DIR/$src_rel" dst="$REPO_ROOT/$dst_rel"
  if [ ! -f "$src" ]; then
    echo "[sync][LỖI] Thiếu file nguồn trong Tools: $src_rel" >&2
    exit 2
  fi
  CHECKED=$((CHECKED + 1))
  if [ "$MODE" = "check" ]; then
    if [ ! -f "$dst" ] || ! cmp -s "$src" "$dst"; then
      echo "[sync] LỆCH: $dst_rel  <-  Tools/$src_rel"
      MISMATCH=$((MISMATCH + 1))
    fi
    return 0
  fi
  if [ -f "$dst" ] && cmp -s "$src" "$dst"; then
    return 0
  fi
  mkdir -p "$(dirname "$dst")"
  install -m "$mode" "$src" "$dst"
  echo "[sync] cập nhật: $dst_rel  <-  Tools/$src_rel"
  SYNCED=$((SYNCED + 1))
}

# --- bytwx-center ---
sync_file "bytwx-center/bytwx-center"             "packages/bytwx-center/usr/bin/bytwx-center" 0755
sync_file "bytwx-center/bytwx-bundles"            "packages/bytwx-center/usr/bin/bytwx-bundles" 0755
sync_file "bytwx-center/data/bytwx-center.desktop" "packages/bytwx-center/usr/share/applications/bytwx-center.desktop"

# --- bytwx-update ---
sync_file "bytwx-update/bytwx-update"             "packages/bytwx-update/usr/bin/bytwx-update" 0755
sync_file "bytwx-update/data/bytwx-update.desktop" "packages/bytwx-update/usr/share/applications/bytwx-update.desktop"
sync_file "bytwx-update/systemd/bytwx-update-check.service" "packages/bytwx-update/usr/lib/systemd/user/bytwx-update-check.service"
sync_file "bytwx-update/systemd/bytwx-update-check.timer"   "packages/bytwx-update/usr/lib/systemd/user/bytwx-update-check.timer"

# --- bytwx-clean ---
sync_file "bytwx-clean/bytwx-clean"               "packages/bytwx-clean/usr/bin/bytwx-clean" 0755
sync_file "bytwx-clean/data/bytwx-clean.desktop"  "packages/bytwx-clean/usr/share/applications/bytwx-clean.desktop"

# --- bytwx-info ---
sync_file "bytwx-info/bytwx-info"                 "packages/bytwx-info/usr/bin/bytwx-info" 0755
sync_file "bytwx-info/data/bytwx-info.desktop"    "packages/bytwx-info/usr/share/applications/bytwx-info.desktop"

# --- bytwx-firstboot ---
sync_file "bytwx-firstboot/bytwx-firstboot"                       "packages/bytwx-firstboot/usr/bin/bytwx-firstboot" 0755
sync_file "bytwx-firstboot/data/bytwx-firstboot.desktop"          "packages/bytwx-firstboot/usr/share/applications/bytwx-firstboot.desktop"
sync_file "bytwx-firstboot/data/bytwx-firstboot-autostart.desktop" "packages/bytwx-firstboot/etc/xdg/autostart/bytwx-firstboot.desktop"

# --- bytwx-security ---
sync_file "security/bytwx-security" "packages/bytwx-security/usr/bin/bytwx-security" 0755
for f in bytwx-ondaccess-setup bytwx-scan-cli bytwx-security-selftest bytwx-usb-scan bytwx-hardening-setup; do
  sync_file "security/tools/$f" "packages/bytwx-security/usr/bin/$f" 0755
done
sync_file "security/data/bytwx-security.desktop" "packages/bytwx-security/usr/share/applications/bytwx-security.desktop"
for f in bytwx-quickscan.service bytwx-quickscan.timer bytwx-usb-scan@.service; do
  sync_file "security/data/systemd/$f" "packages/bytwx-security/lib/systemd/system/$f"
done
sync_file "security/data/udev/99-bytwx-usb-scan.rules" "packages/bytwx-security/etc/udev/rules.d/99-bytwx-usb-scan.rules"

# --- Các công cụ GUI mới (BytwX 0.2): doctor / restore / startup / profile / uninstaller ---
for pkg in bytwx-doctor bytwx-restore bytwx-startup bytwx-profile bytwx-uninstaller; do
  sync_file "$pkg/$pkg" "packages/$pkg/usr/bin/$pkg" 0755
  sync_file "$pkg/data/$pkg.desktop" "packages/$pkg/usr/share/applications/$pkg.desktop"
done

# --- bytwx-extras: toàn bộ bin/ data/ systemd/ rofi/ (trừ README.md) ---
[ -d "$TOOLS_DIR/bytwx-extras" ] || { echo "[sync][LỖI] Thiếu thư mục Tools/bytwx-extras" >&2; exit 2; }
while IFS= read -r -d '' src_abs; do
  rel="${src_abs#"$TOOLS_DIR/bytwx-extras/"}"
  case "$rel" in
    bin/*)        dst="packages/bytwx-extras/usr/bin/${rel#bin/}";        mode=0755 ;;
    data/*)       dst="packages/bytwx-extras/usr/share/applications/${rel#data/}"; mode=0644 ;;
    systemd/*)    dst="packages/bytwx-extras/usr/lib/systemd/user/${rel#systemd/}"; mode=0644 ;;
    rofi/*)       dst="packages/bytwx-extras/usr/share/bytwx/rofi/${rel#rofi/}"; mode=0644 ;;
    README.md)    continue ;;
    *)            continue ;;
  esac
  sync_file "bytwx-extras/$rel" "$dst" "$mode"
done < <(find "$TOOLS_DIR/bytwx-extras" -type f -print0 | sort -z)

# --- bytwx-common: thư viện dùng chung (toàn bộ bytwx_common/*.py trừ README.md) ---
[ -d "$TOOLS_DIR/bytwx-common/bytwx_common" ] || { echo "[sync][LỖI] Thiếu Tools/bytwx-common/bytwx_common" >&2; exit 2; }
while IFS= read -r -d '' src_abs; do
  rel="${src_abs#"$TOOLS_DIR/bytwx-common/"}"
  sync_file "bytwx-common/$rel" "packages/python3-bytwx-common/$rel"
done < <(find "$TOOLS_DIR/bytwx-common" \( -name '__pycache__' -o -name '*.pyc' \) -prune -o -type f ! -name 'README.md' -print0)

# --- mintwelcome: toàn bộ etc/ + usr/ (trừ README.md và .git) ---
[ -d "$TOOLS_DIR/mintwelcome" ] || { echo "[sync][LỖI] Thiếu thư mục Tools/mintwelcome" >&2; exit 2; }
while IFS= read -r -d '' src_abs; do
  rel="${src_abs#"$TOOLS_DIR/mintwelcome/"}"
  sync_file "mintwelcome/$rel" "packages/mintwelcome/$rel"
done < <(find "$TOOLS_DIR/mintwelcome" \( -path '*/.git' -o -path '*/.git/*' \) -prune -o -type f ! -name 'README.md' -print0)

if [ "$MODE" = "check" ]; then
  if [ "$MISMATCH" -gt 0 ]; then
    echo "[sync] PHÁT HIỆN $MISMATCH file trong packages/ LỆCH so với BytwX-Tools." >&2
    echo "[sync] Cách sửa: bash scripts/sync-from-tools.sh ../BytwX-Tools  rồi commit + tăng version debian/changelog." >&2
    exit 1
  fi
  echo "[sync] OK: $CHECKED file trong packages/ khớp BytwX-Tools."
else
  echo "[sync] Xong: cập nhật $SYNCED / kiểm tra $CHECKED file."
fi
