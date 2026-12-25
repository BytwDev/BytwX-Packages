# BytwX-Packages

Patch, script đóng gói và metadata `debian/` cho các gói BytwX. Không commit `.deb` vào Git — CI build và đẩy lên GitHub Releases; `BytwX-OS` tải về khi build ISO.

## Cấu trúc

```text
BytwX-Packages/
├── packages/<tên-gói>/debian/   # control, changelog, rules, install
├── scripts/
│   ├── sync-from-tools.sh       # đồng bộ mã nguồn từ BytwX-Tools
│   ├── gen-update-manifest.py   # sinh update-manifest.json khi đẩy tag
│   └── release-notes.sh         # kiểm tra releases/<tag>.md trước khi đẩy tag
└── .github/workflows/build-debs.yml
```

## Quy trình

```bash
# 1. Đồng bộ mã nguồn (cần clone BytwX-Tools cạnh bên) — lệch là CI đỏ
bash scripts/sync-from-tools.sh ../BytwX-Tools

# 2. Tăng version trong packages/<tên-gói>/debian/changelog

# 3. Viết releases/<tag>.md (bắt buộc — thiếu là CI dừng), commit, rồi đẩy tag MỚI
git tag v0.9.3 && git push origin v0.9.3
```

CI tự phát hiện gói có thay đổi → `dpkg-buildpackage -us -uc --no-sign` → `.deb` lên Artifact. Đẩy tag `v*` để gắn `.deb` vào Release. Tools sửa mà chưa đồng bộ thì build đỏ ngay.

## Quyền & tính bất biến

- Quyền CI theo nguyên tắc ít đặc quyền: workflow mặc định `contents: read`, chỉ job
  `release` có `write`.
- **Release đã tồn tại khi đẩy lại tag ⇒ CI DỪNG** (không xóa/đè asset, không clobber).
  Muốn sửa lỗi: bump version + tag mới.

## Dòng phát hành `v0.1`

- Release dòng `v0.1` được cập nhật bằng **tag mới tăng dần** (`v0.1.1`, `v0.1.2`…) —
  tag đã phát hành là **bất biến**, không đẩy lại, để kênh cập nhật tái lập được và
  chống được downgrade.
- Bản vá đánh mã **`BX01.YYYYMMDD.NN`** (dòng phát hành · ngày · số thứ tự), liệt kê trong `releases/v0.1.fixes.json`.
- Job `release` sinh `update-manifest.json` từ `.deb` + `SHA256SUMS` + `fixes.json`; sai lệch (thiếu gói, thiếu checksum, mã trùng/sai dạng) là CI dừng.
- `bytwx-update` đọc manifest để so từng gói với bản đang cài, hiển thị bảng bản vá,
  **chặn downgrade** (không so sánh được phiên bản là bỏ qua, không cài mù) và ghi
  SHA của `BytwX-Tools` vào manifest (trường `tools`).
- Nếu repo có `scripts/bytwx-minisign.pub` + secret `MINISIGN_SECRETS`, Release kèm
  **`SHA256SUMS.sig`** ký minisign — `bytwx-update` xác minh chữ ký trước khi cài.
  Sinh cặp key: `bash scripts/gen-minisign-key.sh` (chạy một lần trên Linux/WSL).
- Thiếu `releases/<tag>.md` thì CI dừng — không phát hành Release rỗng.

## Lưu ý

- Luôn tăng version trong `debian/changelog` mỗi lần sửa, kết hợp `apt-mark hold` ở `BytwX-OS` để `apt upgrade` không ghi đè.
- Bản gốc các công cụ Mint clone ở `vendor/` của `BytwX-Tools`, chỉ dùng để đối chiếu.
