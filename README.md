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
# 1. Đồng bộ mã nguồn (cần clone BytwX-Tools cạnh bên)
bash scripts/sync-from-tools.sh ../BytwX-Tools

# 2. Tăng version trong packages/<tên-gói>/debian/changelog

# 3. Commit, rồi đẩy tag để phát hành
git tag -f v0.1 && git push -f origin refs/tags/v0.1
```

CI tự phát hiện gói có thay đổi → `dpkg-buildpackage -us -uc --no-sign` → `.deb` lên Artifact. Đẩy tag `v*` để gắn `.deb` vào Release. Tools sửa mà chưa đồng bộ thì build đỏ ngay.

## Dòng phát hành `v0.1`

- Một GitHub Release duy nhất, đẩy lại tag `v0.1` khi bổ sung bản vá.
- Bản vá đánh mã **`BX01.YYYYMMDD.NN`** (dòng phát hành · ngày · số thứ tự), liệt kê trong `releases/v0.1.fixes.json`.
- Job `release` sinh `update-manifest.json` từ `.deb` + `SHA256SUMS` + `fixes.json`; sai lệch (thiếu gói, thiếu checksum, mã trùng/sai dạng) là CI dừng.
- `bytwx-update` đọc manifest để so từng gói với bản đang cài và hiển thị bảng bản vá.
- Thiếu `releases/<tag>.md` thì CI dừng — không phát hành Release rỗng.

## Lưu ý

- Luôn tăng version trong `debian/changelog` mỗi lần sửa, kết hợp `apt-mark hold` ở `BytwX-OS` để `apt upgrade` không ghi đè.
- Bản gốc các công cụ Mint clone ở `vendor/` của `BytwX-Tools`, chỉ dùng để đối chiếu.
