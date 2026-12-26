#!/usr/bin/env bash
# Sinh cặp key minisign để ký kênh cập nhật BytwX — chạy MỘT lần trên Linux/WSL.
#   bash scripts/gen-minisign-key.sh        (nhập mật khẩu bảo vệ file secret)
# Sau đó:
#   1. Commit `bytwx-minisign.pub` vào thư mục `scripts/` của repo này (file công khai).
#   2. Dán nội dung `bytwx-minisign.sec` vào GitHub Secrets, tên `MINISIGN_SECRETS`
#      (Settings → Secrets and variables → Actions), rồi XÓA file .sec khỏi máy.
# Kể từ tag tiếp theo, Release sẽ kèm `SHA256SUMS.sig`; bytwx-update xác minh chữ ký
# trước khi cài (thiếu .sig vẫn hoạt động — giai đoạn chuyển tiếp).
set -euo pipefail
command -v minisign >/dev/null 2>&1 || { echo "Chưa cài minisign: sudo apt install minisign"; exit 1; }
minisign -G -p bytwx-minisign.pub -s bytwx-minisign.sec
echo
echo "Đã tạo 2 file:"
echo "  bytwx-minisign.pub -> commit vào scripts/ của repo"
echo "  bytwx-minisign.sec -> dán vào GitHub Secrets 'MINISIGN_SECRETS', rồi xóa file"
