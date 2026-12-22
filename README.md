# BytwX-Packages

> Patch, script đóng gói và metadata `debian/` cho các gói BytwX tự sửa. **Không commit file `.deb` vào Git** — CI build rồi đẩy `.deb` lên GitHub Releases; `BytwX-OS` tải về khi build ISO.

## Cấu trúc

```text
BytwX-Packages/
├── packages/
│   └── <tên-gói>/          # vd: mintwelcome
│       ├── debian/         # control, changelog, rules, install... (định dạng Debian chuẩn)
│       ├── <mã nguồn/patch>...
└── .github/workflows/build-debs.yml
```

## Cách thêm một gói mới

1. Tạo `packages/<tên-gói>/debian/` với tối thiểu: `control`, `changelog`, `rules` (quyền thực thi), `install` (nếu chỉ chép file).
2. **Luôn tăng version trong `debian/changelog` mỗi lần sửa** — `apt upgrade` trên ISO sẽ không ghi đè được bản custom (kết hợp `apt-mark hold` trong `BytwX-OS`).
3. Push → CI tự phát hiện gói nào có file thay đổi → `dpkg-buildpackage -us -uc --no-sign` → `.deb` lên Artifact; đẩy tag `v*` để gắn `.deb` vào Release.

## Chuẩn `debian/control` mẫu

```text
Source: mintwelcome-bytwx
Section: utils
Priority: optional
Maintainer: Bytw <duonghoangkkirru138dz@gmail.com>
Build-Depends: debhelper-compat (= 13)
Standards-Version: 4.6.2

Package: mintwelcome-bytwx
Architecture: all
Description: BytwX welcome screen (patched mintwelcome)
```

## Liên kết

- `BytwX-Tools`: mã nguồn gốc cần patch.
- `BytwX-OS/scripts/fetch-custom-debs.sh`: nơi sẽ tải `.deb` từ Releases của repo này vào ISO.
