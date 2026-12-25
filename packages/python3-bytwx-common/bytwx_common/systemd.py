# bytwx_common.systemd — kiểm tra trạng thái service, không bao giờ để app báo
# "đã bật" khi chỉ enable trên giấy. Muốn xác minh thật: wait_active với timeout.

import shutil
import time


def _systemctl(args, timeout=8):
    from bytwx_common.proc import run_cmd
    if shutil.which("systemctl") is None:
        return 127, ""
    return run_cmd(["systemctl", *args], timeout=timeout)


def is_active(unit: str) -> bool:
    rc, _ = _systemctl(["is-active", "--quiet", unit])
    return rc == 0


def is_enabled(unit: str) -> bool:
    rc, _ = _systemctl(["is-enabled", "--quiet", unit])
    return rc == 0


def unit_exists(unit: str) -> bool:
    rc, out = _systemctl(["list-unit-files", "--no-legend", unit])
    return rc == 0 and unit in out


def wait_active(unit: str, timeout_s: int = 20) -> bool:
    """Chờ unit chuyển sang active tối đa timeout_s giây — dùng sau enable --now,
    vì systemd trả về thành công trước khi service thật sự chạy xong khởi động."""
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        if is_active(unit):
            return True
        time.sleep(1)
    return is_active(unit)
