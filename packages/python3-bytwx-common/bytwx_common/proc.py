# bytwx_common.proc — chạy tiến trình an toàn cho các app BytwX.
# Quy tắc bắt buộc (theo audit):
#   1. Dữ liệu người dùng KHÔNG BAO GIỜ nội suy vào chuỗi shell — dùng argv.
#   2. Mã thoát được bảo toàn — không có "; true" che lỗi.
#   3. Timeout thật: vòng đọc dòng có thể chờ vô hạn khi tiến trình im lặng —
#      dùng reader thread + queue, quá hạn thì kill CẢ NHÓM tiến trình (killpg).

import os
import queue
import signal
import subprocess
import threading
import time


def run_cmd(args, timeout=30):
    """Chạy lệnh thường (quyền user), capture stdout+stderr.

    Returns: (rc:int, output:str). Lỗi khởi động (không có lệnh) => rc 127.
    """
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=timeout,
                           errors="replace")
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except FileNotFoundError:
        return 127, f"Không tìm thấy lệnh: {args[0] if args else '?'}"
    except subprocess.TimeoutExpired:
        return 124, f"Quá thời gian chờ ({timeout}s)"
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)


def pkexec_argv(args, timeout=3600):
    """Chạy lệnh quyền root qua pkexec bằng ARGV — an toàn tuyệt đối với dữ liệu
    người dùng (ký tự đặc biệt không thể thoát ra để chèn lệnh)."""
    try:
        p = subprocess.run(["pkexec"] + list(args), capture_output=True,
                           text=True, timeout=timeout, errors="replace")
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except FileNotFoundError:
        return 127, "Không tìm thấy pkexec"
    except subprocess.TimeoutExpired:
        return 124, f"Quá thời gian chờ ({timeout}s)"
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)


def run_root_script(script, log=None, timeout=3600, on_line=None):
    """Chạy script bash CỐ ĐỊNH qua pkexec với timeout THẬT.

    - script phải là hằng số của app (không ghép dữ liệu người dùng vào).
    - log: hàm nhận TỪNG dòng output; on_line: giống log (alias, giữ cho ngắn gọn).
    - Quá hạn: SIGTERM cả nhóm tiến trình -> 10s -> SIGKILL; trả 124.
    - Callback chạy trong reader thread — app phải tự chuyển về GUI qua GLib.idle_add.
    """
    cb = log or on_line
    q = queue.Queue()
    try:
        p = subprocess.Popen(["pkexec", "bash", "-c", script],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, errors="replace", start_new_session=True)
    except FileNotFoundError:
        if cb:
            cb("[!] Không tìm thấy pkexec (mã 127).\n")
        return 127
    except Exception as exc:  # noqa: BLE001
        if cb:
            cb(f"[!] {exc}\n")
        return 1
    assert p.stdout is not None

    def _reader():
        try:
            for line in p.stdout:
                q.put(line)
        except Exception:
            pass
        finally:
            q.put(None)

    threading.Thread(target=_reader, daemon=True).start()
    start = time.time()
    while True:
        remaining = timeout - (time.time() - start)
        if remaining <= 0:
            _kill_group(p)
            if cb:
                cb("[!] Quá thời gian chờ — đã dừng tác vụ (mã 124).\n")
            return 124
        try:
            line = q.get(timeout=min(0.5, remaining))
        except queue.Empty:
            continue
        if line is None:
            break
        if cb:
            cb(line)
    return p.wait()


def _kill_group(p: subprocess.Popen):
    """SIGTERM cả nhóm -> đợi 10s -> SIGKILL nếu còn."""
    try:
        os.killpg(p.pid, signal.SIGTERM)
    except (ProcessLookupError, PermissionError, OSError):
        try:
            p.kill()
        except Exception:
            pass
    try:
        p.wait(timeout=10)
        return
    except Exception:
        pass
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except Exception:
        pass
