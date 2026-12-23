# releases/ — Nội dung Release Notes của BytwX

**Quy ước (từ BytwX 0.2, xem AGENTS.md §7b):** mỗi lần phát hành (đẩy tag `v*`) PHẢI có
file `releases/<tag>.md` trong repo. GitHub Actions đọc file này làm **nội dung của
Release** (GitHub → Releases → tag tương ứng). Thiếu file ⇒ **CI DỪNG** trước khi publish.

## Định dạng bắt buộc

```markdown
# BytwX <phiên bản>

<1–2 câu tóm tắt bản này>

### [Highlight]     ← điểm nhấn (1–3 gạch đầu dòng, cái đáng nói nhất)
- ...

### [Add]           ← tính năng / công cụ / gói MỚI
- ...

### [Change]        ← THAY ĐỔI hành vi/cấu hình/giao diện của thứ đang có
- ...

### [Fix]           ← SỬA LỖI
- ...

### [Remove]        ← ĐÃ BỎ (gói, tính năng, file)
- ...

### [Security]      ← (tùy chọn) liên quan bảo mật
- ...

### [Known issues]  ← (tùy chọn) lỗi đã biết + cách né
- ...

### [Test]          ← (tùy chọn) checklist test nhanh bản này
- ...
```

## Quy tắc

1. **Tag v* mà thiếu `releases/<tag>.md` → workflow `Build .deb packages` FAIL** ở job
   `release-notes` (không có Release rỗng/đục lỗ trên GitHub).
2. Nội dung viết **tiếng Việt ngắn gọn**, mỗi gạch đầu dòng 1 dòng; ghi rõ gói nào bị
   bump version (vd `bytwx-update 1.1`).
3. Bản build thử (workflow_dispatch / build nền) không cần file — chỉ tag mới bắt buộc.
4. Muốn xem bản đã phát hành: mỗi file `releases/<tag>.md` = đúng nội dung Release trên
   GitHub (giữ làm lịch sử).
5. Script `scripts/release-notes.sh <tag>` giúp kiểm tra trước khi đẩy tag:
   `bash scripts/release-notes.sh v0.8` → in nội dung sẽ lên Release (thoát 1 nếu thiếu file).
