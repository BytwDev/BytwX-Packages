# BytwX-Packages

> Patch, script đóng gói và metadata `debian/` cho các gói BytwX tự sửa. **Không commit file `.deb` vào Git** — CI build rồi đẩy `.deb` lên GitHub Releases; `BytwX-OS` tải về khi build ISO.

## Cấu trúc

```text
BytwX-Packages/
├── packages/
│   └── <tên-gói>/          # vd: mintwelcome
│       ├── debian/         # control, changelog, rules, install... (định dạng Debian chuẩn)
│       ├── <mã nguồn/patch>...
├── scripts/
│   └── sync-from-tools.sh  # đồng bộ / kiểm tra mã nguồn từ BytwX-Tools
└── .github/workflows/build-debs.yml
```

## Đồng bộ mã nguồn từ BytwX-Tools (bắt buộc)

`BytwX-Tools` là nơi giữ mã nguồn; `packages/<tên-gói>/` giữ bản copy để đóng gói. **Không copy tay.**

```bash
# đứng ở thư mục BytwX-Packages (cần clone BytwX-Tools cạnh bên)
bash scripts/sync-from-tools.sh ../BytwX-Tools          # chép các file lệch sang packages/
bash scripts/sync-from-tools.sh --check ../BytwX-Tools  # chỉ kiểm tra, lệch => exit 1
```

- CI (`build-debs.yml`, job `detect`) tự checkout `BytwDev/BytwX-Tools` và chạy `--check`:
  **Tools sửa mà chưa đồng bộ sang Packages thì build đỏ ngay**, không ra `.deb` cũ.
- Sau khi sync, **luôn tăng version trong `debian/changelog`** của gói vừa sửa rồi mới commit/tag.
- Script chỉ đồng bộ file được cài vào `.deb` (theo `debian/install`); không đụng `debian/`, `tests/`, `security/data/config/` (mẫu cấu hình) hay `README.md`.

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

## Dòng cập nhật lớn `v0.1` + `update-manifest.json`

- `BytwX-Packages` phát hành theo **một dòng lớn `v0.1`** (một GitHub Release duy nhất, đẩy lại tag `v0.1`
  mỗi khi bổ sung gói/sửa lỗi). Các bản sửa lỗi được đánh mã **`BX01001`, `BX01002`…** trong
  `releases/v0.1.fixes.json`.
- Mỗi lần đẩy tag, job `release` chạy `scripts/gen-update-manifest.py` để sinh **`update-manifest.json`**
  (asset của Release) từ `.deb` vừa build + `SHA256SUMS`:
  `line`, `tag`, `version`, `packages[]` (`name`, `version`, `file`, `sha256`, `size`) và
  `fixes[]` (`id`, `title`, `product`, `classification`, `date`, `size`, `packages[]`).
- `bytwx-update` đọc manifest để vẽ bảng bản sửa lỗi kiểu Microsoft Update Catalog và so **từng gói**
  với bản đang cài. Thiếu gói/checksum trong `fixes.json` ⇒ CI DỪNG, không phát hành manifest sai.

## Liên kết

- `BytwX-Tools`: mã nguồn gốc cần patch.
- `BytwX-OS/scripts/fetch-custom-debs.sh`: nơi sẽ tải `.deb` từ Releases của repo này vào ISO.
