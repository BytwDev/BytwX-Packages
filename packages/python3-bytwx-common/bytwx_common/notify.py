# bytwx_common.notify — thông báo desktop; chạy được cả từ root (udev/systemd):
# tự tìm session bus của user đang đăng nhập như bytwx-usb-scan.

import glob
import subprocess


def notify(title: str, body: str = "", icon: str = "bytwx-logo", app: str = "BytwX") -> bool:
    """Gửi notify-send. Trả về True nếu gửi được tới ít nhất một phiên đăng nhập."""
    try:
        subprocess.run(["notify-send", "-a", app, "-i", icon, title, body],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       timeout=10, check=True)
        return True
    except (FileNotFoundError, subprocess.SubprocessError, OSError):
        pass
    # Đang chạy root (udev/systemd): gửi qua bus của user đang đăng nhập
    for uid_dir in sorted(glob.glob("/run/user/*")):
        if not uid_dir.rsplit("/", 1)[-1].isdigit():
            continue
        bus = f"{uid_dir}/bus"
        try:
            subprocess.run(
                ["runuser", "-u", f"#{uid_dir.rsplit('/', 1)[-1]}", "--",
                 "env", f"DBUS_SESSION_BUS_ADDRESS=unix:path={bus}",
                 "notify-send", "-a", app, "-i", icon, title, body],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                timeout=10, check=True)
            return True
        except (FileNotFoundError, subprocess.SubprocessError, OSError):
            continue
    return False
