#!/usr/bin/env python3
# language: python3 · file: scripts/gen-update-manifest.py · target: CI release job (GitHub Actions) / Linux
# Sinh `update-manifest.json` cho một Release của BytwX-Packages (dòng cập nhật lớn, vd v0.1).
#
#   gen-update-manifest.py --tag v0.1 --out out --fixes releases/v0.1.fixes.json --dest out/update-manifest.json
#
# Đầu vào:
#   out/*.deb        — các gói vừa build (đã tải từ Artifact về out/)
#   out/SHA256SUMS   — sha256sum của đúng các .deb đó (sinh ngay trước bước này)
#   releases/<tag>.fixes.json — danh sách bản vá, mã dạng BX01.YYYYMMDD.NN (viết tay, chỉ ghi id/title/classification/date/packages)
# Đầu ra:
#   update-manifest.json gồm:
#     schema, line, tag, version, generated_at
#     packages[] : {name, version, file, sha256, size}       — TOÀN BỘ .deb của Release (bytwx-update so theo đây)
#     fixes[]    : {id, title, product, classification, date, size, packages[{name, version, file, sha256}]}
# Quy tắc nghiêm ngặt: thiếu SHA256SUMS, .deb không có trong SHA256SUMS, gói trong fixes không có trong out/
# hoặc id trùng/sai định dạng => THOÁT 1 (CI DỪNG, không phát hành manifest sai).
import argparse
import datetime
import json
import os
import re
import sys


def human_size(n):
    n = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if abs(n) < 1024 or unit == "GB":
            if unit == "B":
                return f"{int(n)} B"
            return f"{n:.1f} {unit}".replace(".", ",")
        n /= 1024
    return f"{n:.1f} GB"


def parse_deb(name):
    if not name.endswith(".deb"):
        return None
    parts = name[:-4].rsplit("_", 2)
    if len(parts) != 3:
        return None
    pkg, ver, arch = parts
    return pkg, ver, arch


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--fixes", default="",
                    help="releases/<tag>.fixes.json — TÙY CHỌN; thiếu => fixes=[] (manifest vẫn đủ packages[] cho bytwx-update)")
    ap.add_argument("--dest", required=True)
    ap.add_argument("--tools-sha", default="", help="commit SHA của BytwX-Tools đã đồng bộ (provenance)")
    args = ap.parse_args()

    out = args.out
    sums_path = os.path.join(out, "SHA256SUMS")
    if not os.path.isfile(sums_path):
        print(f"[manifest][LỖI] Thiếu {sums_path}", file=sys.stderr)
        return 1
    sums = {}
    with open(sums_path, encoding="utf-8") as fh:
        for line in fh:
            bits = line.split()
            if len(bits) >= 2:
                sums[bits[1].lstrip("*")] = bits[0].lower()
    if not sums:
        print("[manifest][LỖI] SHA256SUMS rỗng", file=sys.stderr)
        return 1

    debs = sorted(f for f in os.listdir(out) if f.endswith(".deb"))
    if not debs:
        print("[manifest][LỖI] Không có .deb nào trong", out, file=sys.stderr)
        return 1

    by_pkg = {}
    all_packages = []
    for f in debs:
        parsed = parse_deb(f)
        if not parsed:
            print(f"[manifest][LỖI] Tên .deb không hợp lệ (cần <gói>_<phiên bản>_<kiến trúc>.deb): {f}",
                  file=sys.stderr)
            return 1
        pkg, ver, _arch = parsed
        sha = sums.get(f)
        if not sha or not re.fullmatch(r"[0-9a-f]{64}", sha):
            print(f"[manifest][LỖI] {f} không có SHA256 hợp lệ trong SHA256SUMS", file=sys.stderr)
            return 1
        size = os.path.getsize(os.path.join(out, f))
        entry = {"name": pkg, "version": ver, "file": f, "sha256": sha, "size": size}
        by_pkg[pkg] = entry
        all_packages.append(entry)
    missing_sums = sorted(set(sums) - set(debs))
    if missing_sums:
        print("[manifest][LỖI] SHA256SUMS có file không tồn tại trong out/: " + ", ".join(missing_sums),
              file=sys.stderr)
        return 1

    fx_doc = {}
    if args.fixes and os.path.isfile(args.fixes):
        with open(args.fixes, encoding="utf-8") as fh:
            fx_doc = json.load(fh)
        raw_fixes = fx_doc.get("fixes")
        if not isinstance(raw_fixes, list) or not raw_fixes:
            print(f"[manifest][LỖI] {args.fixes} thiếu mảng fixes[]", file=sys.stderr)
            return 1
    else:
        # Không có fixes.json (vd Release tăng gói mới không kèm bản vá): vẫn sinh
        # manifest với fixes=[] — bytwx-update cần packages[] để so/ghi nhận cập nhật.
        if args.fixes:
            print(f"[manifest][LỖI] Không thấy file fixes: {args.fixes}", file=sys.stderr)
            return 1

    def fix_key(fid):
        m = re.fullmatch(r"BX(\d{2})\.(\d{8})\.(\d{2})", fid)
        if m:
            return (m.group(1), m.group(2), int(m.group(3)))
        return ("99", "99999999", 99)

    raw_fixes = sorted(raw_fixes, key=lambda fx: fix_key(str(fx.get("id") or "")))
    seen = set()
    fixes = []
    for fx in raw_fixes:
        fid = str(fx.get("id") or "").strip()
        if not re.fullmatch(r"BX\d{2}\.\d{8}\.\d{2}", fid):
            print(f"[manifest][LỖI] Mã bản vá không hợp lệ (dạng BX01.YYYYMMDD.NN, vd BX01.20261224.01): {fid!r}",
                  file=sys.stderr)
            return 1
        if fid in seen:
            print(f"[manifest][LỖI] Trùng mã bản sửa lỗi: {fid}", file=sys.stderr)
            return 1
        seen.add(fid)
        title = str(fx.get("title") or "").strip()
        if not title:
            print(f"[manifest][LỖI] {fid} thiếu title", file=sys.stderr)
            return 1
        wanted = fx.get("packages") or []
        if not isinstance(wanted, list):
            print(f"[manifest][LỖI] {fid}: packages phải là mảng tên gói", file=sys.stderr)
            return 1
        pkgs = []
        total = 0
        for name in wanted:
            ent = by_pkg.get(str(name))
            if not ent:
                print(f"[manifest][LỖI] {fid} nhắc gói '{name}' nhưng Release không có .deb của gói đó",
                      file=sys.stderr)
                return 1
            pkgs.append({"name": ent["name"], "version": ent["version"],
                         "file": ent["file"], "sha256": ent["sha256"]})
            total += ent["size"]
        product = str(fx.get("product") or ", ".join(p["name"] for p in pkgs) or "BytwX").strip()
        fixes.append({
            "id": fid,
            "title": title,
            "product": product,
            "classification": str(fx.get("classification") or "Cải tiến").strip(),
            "date": str(fx.get("date") or datetime.date.today().isoformat()).strip(),
            "size": human_size(total) if pkgs else "—",
            "packages": pkgs,
        })

    manifest = {
        "schema": 1,
        "line": str(fx_doc.get("line") or args.tag).strip(),
        "tag": args.tag,
        "version": str(fx_doc.get("version") or args.tag.lstrip("v")).strip(),
        "generated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tools": {"repo": "BytwDev/BytwX-Tools", "sha": args.tools_sha},
        "packages": sorted(all_packages, key=lambda e: e["name"]),
        "fixes": fixes,
    }
    with open(args.dest, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(f"[manifest] OK: dòng {manifest['line']} · {len(all_packages)} gói · {len(fixes)} bản sửa lỗi "
          f"-> {args.dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
