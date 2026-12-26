# bytwx_common.task — Task Runner: state machine cho tác vụ nền của app BytwX.
# Kiến trúc UI / Service / Privileged backend:
#   UI (GTK)  -> TaskRunner.start(action, fn, ...)  -> worker thread chạy fn(task)
#   fn(task)  -> task.progress(...), task.set_state(...); KHÔNG đụng GTK main loop
#   UI        -> task.on_progress / task.on_finished callback (được đưa về idle_add bởi app)
# Trạng thái: pending -> running -> success | failed | cancelled | skipped

import threading


class Task:
    """Đối tượng tác vụ — app giữ lại để cancel/retry."""

    def __init__(self, action, args, fn, on_progress, on_finished):
        self.action = action
        self.args = args
        self.state = "pending"
        self.progress_value = 0.0
        self.message = ""
        self.error = None
        self.result = None
        self._fn = fn
        self._on_progress = on_progress
        self._on_finished = on_finished
        self._cancel = threading.Event()
        self._thread = None

    def progress(self, fraction: float, message: str = ""):
        """Gọi từ worker: cập nhật tiến trình (0.0–1.0) + thông điệp."""
        self.progress_value = max(0.0, min(1.0, float(fraction)))
        self.message = message
        if self._on_progress:
            self._on_progress(self)

    def is_cancelled(self) -> bool:
        """Worker kiểm tra định kỳ và tự thoát gọn khi True."""
        return self._cancel.is_set()

    def set_state(self, state: str):
        if state in ("pending", "running", "success", "failed", "cancelled", "skipped"):
            self.state = state

    def cancel(self):
        self._cancel.set()


class TaskRunner:
    """Quản lý danh sách tác vụ nền cho một app.

    service.start(action="timeshift.restore", args={...}, fn=_do_restore)
      -> Task (đã chạy ở worker thread)
    Callbacks on_progress(task) / on_finished(task) do app cung cấp và tự
    đưa về GUI thread (GLib.idle_add) — thư viện không đụng GTK.
    """

    def __init__(self):
        self.tasks: dict[str, Task] = {}
        self._lock = threading.Lock()
        self._seq = 0

    def start(self, action: str, fn, args: dict = None,
              on_progress=None, on_finished=None) -> Task:
        with self._lock:
            self._seq += 1
            tid = f"{action}#{self._seq}"
        task = Task(action, dict(args or {}), fn, on_progress, on_finished)
        with self._lock:
            self.tasks[tid] = task

        def worker():
            task.set_state("running")
            try:
                result = fn(task)
                task.result = result
                if task.is_cancelled():
                    task.set_state("cancelled")
                elif isinstance(result, int) and result != 0:
                    # Quy ước: fn trả về int != 0 = thất bại (không cần raise)
                    task.error = f"Mã thoát {result}"
                    task.set_state("failed")
                else:
                    task.set_state("success")
            except Exception as exc:  # noqa: BLE001
                task.error = str(exc)
                task.set_state("failed")
            # on_finished LUÔN được gọi (kể cả cancelled) — app cần biết task đã dừng
            if on_finished:
                on_finished(task)

        task._thread = threading.Thread(target=worker, daemon=True,
                                        name=f"bytwx-task-{tid}")
        task._thread.start()
        return task

    def cancel(self, task: Task):
        task.cancel()

    def cancel_all(self):
        for t in self.tasks.values():
            if t.state in ("pending", "running"):
                t.cancel()
