# bytwx_common.log — ghi log ra tệp, tự che giá trị nhạy cảm (token/password/key).
# LƯU Ý: redact là LỚP PHÒNG THỦ CUỐI theo mẫu phổ biến — tốt nhất vẫn KHÔNG ghi
# secret vào log từ đầu (mẫu giá trị lạ có thể lọt). Không coi đây là bảo vệ hoàn chỉnh.

import datetime
import os
import re

# Khóa nhạy cảm dạng key=value / key: value (giá trị không chứa khoảng trắng)
_REDACT_KV = re.compile(
    r"(?i)\b(password|passwd|token|secret|api[_-]?key|apikey|cookie)"
    r"(\s*[=:]\s*)(\S+)")
# Header Authorization (kể cả 'Bearer <token>' — token phải biến mất hoàn toàn)
_REDACT_AUTH = re.compile(
    r"(?i)\b(authorization\s*:\s*)(bearer\s+)?([A-Za-z0-9._~+/=-]+)")
# Giá trị có dấu nháy: password="có dấu cách" / 'token': 'xyz' — che đến nháy đóng
_REDACT_QUOTED = re.compile(
    r"(?i)(\b(password|passwd|token|secret|api[_-]?key|apikey|cookie)\b"
    r"\s*[=:]\s*)(\"[^\"]*\"|'[^']*')")
# URL có basic-auth: https://user:pass@host
_REDACT_URL = re.compile(r"(?i)(https?://[^\s/:@]+:)[^\s/@]+@")
# JSON style: "password": "giá trị"
_REDACT_JSON = re.compile(
    r'(?i)("(?:password|passwd|token|secret|api[_-]?key|apikey|cookie)"\s*:\s*)"([^"]*)"')


def redact(text: str) -> str:
    """Che giá trị nhạy cảm (best-effort, nhiều mẫu chồng nhau).
    Thứ tự: JSON quote → quote → Authorization/Bearer → key=value → URL basic-auth."""
    if not text:
        return text
    out = _REDACT_JSON.sub(r'\1"***REDACTED***"', text)
    out = _REDACT_QUOTED.sub(r"\1'***REDACTED***'", out)
    out = _REDACT_AUTH.sub(r"\1\2***REDACTED***", out)
    out = _REDACT_KV.sub(r"\1\2***REDACTED***", out)
    out = _REDACT_URL.sub(r"\1***REDACTED***@", out)
    return out





def log_to_file(path: str, message: str):
    """Ghi 1 dòng log có timestamp + redact; lỗi đĩa không được làm app gãy."""
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        stamp = datetime.datetime.now().strftime("%F %T")
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(f"{stamp} {redact(message.rstrip())}\n")
    except OSError:
        pass
