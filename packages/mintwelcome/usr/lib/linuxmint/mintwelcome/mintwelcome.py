#!/usr/bin/python3
# language: Python 3 (PyGObject GTK3) · file: BytwX-Tools/mintwelcome/usr/lib/linuxmint/mintwelcome/mintwelcome.py
# BytwX Welcome 0.3 — màn hình chào mừng (gói mintwelcome, giữ nguyên tên gói để tích hợp Mint).
# Giao diện 5 thẻ (dựng hoàn toàn bằng code, không phụ thuộc mintwelcome.ui của Mint):
#   1. Thiết lập nhanh       — First Boot, bàn phím, bộ gõ tiếng Việt
#   2. Phần cứng & Driver    — Driver Manager, BytwX Center (Thiết bị), bytwx-info
#   3. Giao diện & Hiệu ứng  — Win11 / Truyền thống / Docklike, bật-tắt picom, cài đặt XFCE
#   4. Gói việc làm          — Dev / Đồ họa / Sáng tạo & Văn phòng (một chạm, tải khi cần)
#   5. Cập nhật & An toàn    — BytwX Update, BytwX Security, Timeshift, BytwX Center
# Mọi nút chỉ MỞ công cụ tương ứng (không tự cài gì). Tắt checkbox "Hiện khi đăng nhập" bằng cờ norun.
import gettext
import locale
import os
import shutil
import subprocess

try:
    import gi
    gi.require_version("Gtk", "3.0")
    from gi.repository import Gdk, GLib, Gtk
except Exception as exc:  # noqa: BLE001
    raise SystemExit(f"Không nạp được GTK3: {exc}")

GLib.set_prgname("mintwelcome")

NORUN_FLAG = os.path.expanduser("~/.linuxmint/mintwelcome/norun.flag")
REPO_URL = "https://github.com/BytwDev/BytwX-OS"

# i18n (giữ nguyên domain mintwelcome để không đụng bản dịch Mint)
try:
    gettext.install("mintwelcome", "/usr/share/linuxmint/locale")
    from locale import gettext as _
    locale.bindtextdomain("mintwelcome", "/usr/share/linuxmint/locale")
    locale.textdomain("mintwelcome")
except Exception:  # noqa: BLE001
    def _(*args, **kwargs):  # type: ignore
        return args[0] if args else ""

CSS = b"""
window { background-color: #17181c; color: #e6e6e6; }
label { color: #e6e6e6; }
.card { background-color: #1e2026; border: 1px solid #2f323a; border-radius: 10px; padding: 14px; }
.hero-title { font-size: 28px; font-weight: bold; }
.hero-sub { color: #a8abb3; font-size: 11pt; }
.card-title { font-size: 14pt; font-weight: bold; color: #ffffff; }
.card-desc { color: #b8bbc3; }
.hint { color: #8ab4ff; }
button { background-image: none; background-color: #24262c; color: #e6e6e6;
         border: 1px solid #3a3d46; border-radius: 6px; padding: 6px 14px; box-shadow: none; }
button:hover { background-color: #2f323a; border-color: #5a5e69; }
button.primary { background-color: #2f6feb; border-color: #4c8dff; color: #ffffff; }
button.primary:hover { background-color: #3b7bf5; }
checkbutton { color: #e6e6e6; }
"""


def os_info() -> tuple[str, str]:
    pretty, version = "BytwX", "0.2"
    try:
        with open("/etc/os-release", encoding="utf-8") as fh:
            data = {}
            for line in fh:
                if "=" in line:
                    k, v = line.strip().split("=", 1)
                    data[k] = v.strip().strip('"')
        pretty = data.get("PRETTY_NAME", pretty)
        version = data.get("VERSION_ID", version)
    except OSError:
        pass
    return pretty, version


class WelcomeApp(Gtk.Window):
    def __init__(self):
        super().__init__(title="Chào mừng đến với BytwX")
        self.set_default_size(960, 700)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_icon_name("bytwx-logo")
        self._apply_css()

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(outer)

        # ---------- Hero ----------
        hero = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        hero.set_border_width(20)
        logo = Gtk.Image.new_from_icon_name("bytwx-logo", Gtk.IconSize.DIALOG)
        logo.set_pixel_size(72)
        hero.pack_start(logo, False, False, 0)
        hbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        pretty, _ver = os_info()
        t = Gtk.Label(xalign=0, label="Chào mừng đến với BytwX")
        t.get_style_context().add_class("hero-title")
        hbox.pack_start(t, False, False, 0)
        s = Gtk.Label(xalign=0, label=(
            f"{pretty} · Linux Mint 27 “Adrien” XFCE remaster · giao diện Fluent tối kiểu Windows 11. "
            "Chọn một thẻ bên dưới để bắt đầu — mọi thứ đều chỉnh lại được sau."))
        s.set_line_wrap(True)
        s.set_max_width_chars(95)
        s.get_style_context().add_class("hero-sub")
        hbox.pack_start(s, False, False, 0)
        hero.pack_start(hbox, True, True, 0)
        outer.pack_start(hero, False, False, 0)

        # ---------- Nội dung cuộn 5 thẻ ----------
        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        content.set_border_width(18)
        scroll.add(content)
        outer.pack_start(scroll, True, True, 0)

        self.status = Gtk.Label(xalign=0, label="")
        self.status.get_style_context().add_class("hint")
        self.status.set_line_wrap(True)

        # 1) Thiết lập nhanh
        self._card(content, "1 · Thiết lập nhanh",
                   "Chạy lại trợ lý 4 bước (ngôn ngữ, phần cứng, giao diện, an toàn) hoặc mở nhanh cài đặt bàn phím / bộ gõ.",
                   [("Mở BytwX First Boot (4 bước)", ["bytwx-firstboot", "--force"], True),
                    ("Cài đặt bàn phím", ["xfce4-keyboard-settings"], False),
                    ("Cấu hình bộ gõ fcitx5", ["fcitx5-configtool"], False),
                    ("Cài đặt ngôn ngữ", ["mintlocale"], False)])

        # 2) Phần cứng & Driver
        self._card(content, "2 · Phần cứng & Driver",
                   "Cài driver GPU / Wi-Fi / firmware còn thiếu, xem nhanh CPU, RAM, GPU, nhiệt độ và sức khỏe SSD/NVMe.",
                   [("Trình quản lý Driver", ["mintdrivers"], True),
                    ("Thông tin hệ thống (bytwx-info)", "info", False),
                    ("BytwX Center — Thiết bị", ["bytwx-center"], False)])

        # 3) Giao diện & Hiệu ứng
        self._card(content, "3 · Giao diện & Hiệu ứng",
                   "Mặc định: Fluent Dark + icon Fluent-dark + con trỏ BytwX + taskbar đáy 44px kiểu Windows 11. "
                   "Đổi bố cục hoặc 3 preset hiệu ứng (Nhẹ / Mượt / Kính mờ) bất cứ lúc nào.",
                   [("Win11 (mặc định)", ["bytwx-layout", "win11"], False),
                    ("Truyền thống (Mint)", ["bytwx-layout", "traditional"], False),
                    ("Hiệu ứng Mượt (picom)", ["bytwx-effects", "smooth"], False),
                    ("Hiệu ứng Kính mờ (blur)", ["bytwx-effects", "blur"], False),
                    ("Hiệu ứng Nhẹ (VM/FPS)", ["bytwx-effects", "light"], False),
                    ("Cài đặt giao diện XFCE", ["xfce4-appearance-settings"], False)])

        # 4) Gói việc làm
        self._card(content, "4 · Gói việc làm (một chạm)",
                   "ISO BytwX giữ gọn: phần lõi nhẹ đã có sẵn, phần nặng chỉ tải khi bạn bấm (APT + Flatpak, cần mạng). "
                   "Cài xong app có ngay trong menu ứng dụng.",
                   [("💻 Cài gói Dev", "bundle:dev", False),
                    ("🎨 Cài gói Đồ họa & Ảnh", "bundle:graphics", False),
                    ("🎬 Cài gói Sáng tạo & Văn phòng", "bundle:creator", False),
                    ("Mở BytwX Center", ["bytwx-center"], False)])

        # 5) Cập nhật & An toàn
        self._card(content, "5 · Cập nhật & An toàn",
                   "BytwX Update gom mọi cập nhật vào một chỗ (gói BytwX + APT + Flatpak + firmware + ClamAV) "
                   "và tự nhắc tạo mốc BytwX Restore trước khi cập nhật lớn. BytwX Security là “Defender” của BytwX.",
                   [("Mở BytwX Update", ["bytwx-update"], True),
                    ("Mở BytwX Restore (mốc khôi phục)", ["bytwx-restore"], False),
                    ("Mở BytwX Doctor (sửa lỗi 1 chạm)", ["bytwx-doctor"], False),
                    ("Mở BytwX Security", ["bytwx-security"], False),
                    ("Tạo snapshot Timeshift", "timeshift", False),
                    ("Dự án BytwX trên GitHub", "repo", False)])

        # 6) Phím tắt & mẹo nhanh
        self._card(content, "6 · Phím tắt & mẹo nhanh",
                   "Dùng máy nhanh hơn kiểu Windows 11: tìm kiếm Spotlight (Alt+Space), OCR lấy chữ từ màn hình, "
                   "lịch sử clipboard, ánh sáng đêm, chia sẻ Wi-Fi bằng QR.",
                   [("Xem tất cả phím tắt", ["bytwx-shortcuts"], False),
                    ("Spotlight (Alt+Space)", ["bytwx-spotlight"], False),
                    ("OCR chữ từ màn hình", ["bytwx-ocr"], False),
                    ("Lịch sử clipboard (Super+V)", ["bytwx-clipboard"], False),
                    ("Ánh sáng đêm", ["bytwx-nightlight", "on"], False),
                    ("Chia sẻ Wi-Fi (QR)", ["bytwx-wifi-qr"], False),
                    ("Sao lưu cấu hình", ["bytwx-profile"], False)])

        content.pack_start(self.status, False, False, 0)

        # ---------- Chân trang ----------
        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        footer.set_border_width(14)
        self.chk_autostart = Gtk.CheckButton(label="Hiện cửa sổ này mỗi lần đăng nhập")
        self.chk_autostart.set_active(not os.path.exists(NORUN_FLAG))
        self.chk_autostart.connect("toggled", self._on_autostart_toggled)
        footer.pack_start(self.chk_autostart, False, False, 0)
        hint = Gtk.Label(xalign=0, label="Phím tắt: Super+Space menu BytwX · Alt+Space Spotlight · Super+V clipboard · Super+Shift+O OCR · Super+Mũi tên chia cửa sổ · Super+/ xem tất cả phím tắt")
        hint.get_style_context().add_class("card-desc")
        hint.set_line_wrap(True)
        footer.pack_start(hint, True, True, 8)
        btn_close = Gtk.Button(label="Đóng")
        btn_close.connect("clicked", lambda _b: self.close())
        footer.pack_end(btn_close, False, False, 0)
        outer.pack_start(footer, False, False, 0)

        self.connect("destroy", Gtk.main_quit)
        self.show_all()

    # ---------- tiện ích ----------
    def _apply_css(self):
        try:
            theme = Gtk.Settings.get_default().get_property("gtk-theme-name") or ""
            if "light" in theme.lower():
                return  # Fluent-Light tự lo — không nạp CSS tối
        except Exception:
            pass
        try:
            prov = Gtk.CssProvider()
            prov.load_from_data(CSS)
            scr = Gdk.Screen.get_default()
            if scr is not None:
                Gtk.StyleContext.add_provider_for_screen(scr, prov, Gtk.STYLE_PROVIDER_PRIORITY_USER)
        except Exception:  # noqa: BLE001
            pass

    def _set_status(self, text: str):
        self.status.set_text(text)

    def _card(self, parent, title: str, desc: str, actions):
        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        card.get_style_context().add_class("card")
        tl = Gtk.Label(xalign=0, label=title)
        tl.get_style_context().add_class("card-title")
        card.pack_start(tl, False, False, 0)
        dl = Gtk.Label(xalign=0, label=desc)
        dl.set_line_wrap(True)
        dl.set_max_width_chars(110)
        dl.get_style_context().add_class("card-desc")
        card.pack_start(dl, False, False, 0)
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        row.set_margin_top(4)
        # Dùng FlowBox để nút tự xuống dòng khi cửa sổ hẹp
        flow = Gtk.FlowBox()
        flow.set_selection_mode(Gtk.SelectionMode.NONE)
        flow.set_max_children_per_line(6)
        flow.set_column_spacing(8)
        flow.set_row_spacing(6)
        for label, action, primary in actions:
            btn = Gtk.Button(label=label)
            if primary:
                btn.get_style_context().add_class("primary")
            btn.connect("clicked", lambda _b, a=action, lbl=label: self._do(a, lbl))
            flow.add(btn)
        card.pack_start(flow, False, False, 0)
        parent.pack_start(card, False, False, 0)
        return card

    def _do(self, action, label: str):
        if action == "info":
            self._launch(["xfce4-terminal", "--hold", "-x", "bytwx-info", "--pause"],
                         "Mở bytwx-info trong terminal…")
        elif action == "effects":
            self._toggle_picom()
        elif isinstance(action, str) and action.startswith("bundle:"):
            self._run_bundle(action.split(":", 1)[1], label)
        elif action == "timeshift":
            self._launch(["pkexec", "timeshift-gtk"], "Đang mở Timeshift (cần mật khẩu quản trị)…")
        elif action == "repo":
            self._launch(["xdg-open", REPO_URL], "Đang mở GitHub BytwX-OS…")
        elif isinstance(action, list):
            exe = action[0]
            if not shutil.which(exe):
                self._set_status(f"Chưa có lệnh '{exe}' trên hệ thống. "
                                 "Hãy dùng BytwX Center hoặc cài bổ sung gói tương ứng.")
                return
            self._launch(action, f"Đang mở: {label}…")

    def _launch(self, cmd, msg: str):
        try:
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self._set_status(msg)
        except Exception as exc:  # noqa: BLE001
            self._set_status(f"Không mở được: {exc}")

    def _toggle_picom(self):
        if not shutil.which("bytwx-effects"):
            self._set_status("Chưa có lệnh 'bytwx-effects' (thuộc BytwX-Desktop).")
            return
        try:
            st = subprocess.run(["bytwx-effects", "status"], capture_output=True,
                                text=True, timeout=10, errors="replace").stdout
            want = "off" if "ĐANG CHẠY" in st else "on"
            p = subprocess.run(["bytwx-effects", want], capture_output=True,
                               text=True, timeout=40, errors="replace")
            out = (p.stdout + p.stderr).strip()
            self._set_status(out or ("Đã bật hiệu ứng picom." if want == "on" else "Đã tắt hiệu ứng picom."))
        except Exception as exc:  # noqa: BLE001
            self._set_status(f"Lỗi đổi hiệu ứng: {exc}")

    def _run_bundle(self, key: str, label: str):
        if not shutil.which("bytwx-bundles"):
            self._set_status("Thiếu /usr/bin/bytwx-bundles (thuộc gói bytwx-center) — hãy mở BytwX Center → Gói việc làm.")
            return
        try:
            subprocess.Popen(["pkexec", "bytwx-bundles", key])
            self._set_status(f"Đang chạy: {label}. Nhập mật khẩu quản trị nếu được hỏi; quá trình tải có thể mất 5–20 phút. "
                             "Theo dõi tiến độ trong BytwX Center → Gói việc làm hoặc cửa sổ terminal của pkexec.")
        except Exception as exc:  # noqa: BLE001
            self._set_status(f"Không chạy được gói: {exc}")

    def _on_autostart_toggled(self, chk):
        try:
            if chk.get_active():
                if os.path.exists(NORUN_FLAG):
                    os.remove(NORUN_FLAG)
            else:
                os.makedirs(os.path.dirname(NORUN_FLAG), exist_ok=True)
                with open(NORUN_FLAG, "w", encoding="utf-8") as fh:
                    fh.write("no-run\n")
        except OSError as exc:
            self._set_status(f"Không ghi được cài đặt tự khởi động: {exc}")


if __name__ == "__main__":
    WelcomeApp()
    Gtk.main()
