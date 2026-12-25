# bytwx_common.log — ghi log ra tệp, tự che giá trị nhạy cảm (token/password/key).

import datetime
import os
import re

# Cặp khóa=giá trị nhạy cảm: giữ tên khóa, thay giá trị bằng ***REDACTED***
_REDACT = re.compile(
    r"(?i)\b(password|passwd|token|secret|api[_-]?key|apikey|authorization|cookie)"
    r"(\s*[=:]\s*)(\S+)")
_REDACT_URL = re.compile(r"(?i)(https?://[^\s/:@]+:)[^\s/@]+@")


def redact(text: str) -> str:
    """Che giá trị nhạy cảm trong chuỗi log (giữ cấu trúc để gỡ lỗi)."""
    if not text:
        return text
    out = _REDACT.sub(r"\1\2***REDACTED***", text)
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
