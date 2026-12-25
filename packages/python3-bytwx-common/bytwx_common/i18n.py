# bytwx_common.i18n — chuỗi hiển thị vi/en cho các app BytwX (không phụ thuộc gettext
# để app đóng gói độc lập; chuỗi mới thêm vào STRINGS là dùng được ngay).

import os

STRINGS = {
    "ok":            {"vi": "Hoàn tất", "en": "Done"},
    "partial":       {"vi": "Hoàn tất một phần", "en": "Partially completed"},
    "failed":        {"vi": "Thất bại", "en": "Failed"},
    "skipped":       {"vi": "Đã bỏ qua", "en": "Skipped"},
    "not_applicable": {"vi": "Không áp dụng", "en": "Not applicable"},
    "unknown":       {"vi": "Chưa rõ", "en": "Unknown"},
    "retry":         {"vi": "Thử lại", "en": "Retry"},
    "close":         {"vi": "Đóng", "en": "Close"},
    "install":       {"vi": "Cài đặt", "en": "Install"},
    "uninstall":     {"vi": "Gỡ cài đặt", "en": "Uninstall"},
    "scan":          {"vi": "Quét", "en": "Scan"},
    "cancel":        {"vi": "Hủy", "en": "Cancel"},
    "needs_admin":   {"vi": "Cần quyền quản trị", "en": "Administrator permission required"},
    "timeout":       {"vi": "Quá thời gian chờ — đã dừng", "en": "Timed out — stopped"},
    "network_error": {"vi": "Không kiểm tra được (mất mạng?)", "en": "Check failed (offline?)"},
}

_CURRENT = None


def detect_lang() -> str:
    """Ngôn ngữ hiện tại: biến BYTWX_LANG > LANG (vi* => vi, còn lại en)."""
    env = os.environ.get("BYTWX_LANG") or os.environ.get("LANG") or "en"
    return "vi" if env.lower().startswith("vi") else "en"


def set_lang(lang: str) -> None:
    global _CURRENT
    _CURRENT = "vi" if str(lang).lower().startswith("vi") else "en"


def tr(key: str, lang: str = None) -> str:
    """Dịch 1 khóa; thiếu khóa trả về chính key (không bao giờ ném exception)."""
    lang = lang or _CURRENT or detect_lang()
    entry = STRINGS.get(key)
    if not entry:
        return key
    return entry.get(lang) or entry.get("vi") or key
