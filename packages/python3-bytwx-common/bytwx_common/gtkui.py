# bytwx_common.gtkui — phần GTK3 của thư viện: nạp CSS Sáng/Tối dùng chung và
# toast. Import gi BÊN TRONG hàm để các tool không-GTK (CLI, test) vẫn import
# được phần còn lại của thư viện.

import os

# Bảng màu đồng bộ với BytwX-Desktop/configs/bytwx-palette*.css (Fluent):
_CSS_LIGHT = {
    "win": "#f3f3f3", "card": "#fbfbfb", "head": "#ececec",
    "border": "rgba(0, 0, 0, 0.06)", "text": "#1b1b1b", "text2": "#5f5f5f",
    "accent": "#0067c0", "accent_soft": "rgba(0, 103, 192, 0.10)",
    "btn": "#f7f7f8", "btn_hover": "#efeff1", "btn_border": "rgba(0, 0, 0, 0.10)",
    "log_bg": "#f6f6f7", "disabled": "#a5a5a8",
}
_CSS_DARK = {
    "win": "#202020", "card": "#2b2b2b", "head": "#1b1b1b",
    "border": "rgba(255, 255, 255, 0.07)", "text": "#f3f3f3", "text2": "#b4b4b4",
    "accent": "#60cdff", "accent_soft": "rgba(96, 205, 255, 0.12)",
    "btn": "#333333", "btn_hover": "#3a3a3a", "btn_border": "rgba(255, 255, 255, 0.10)",
    "log_bg": "#242424", "disabled": "#6e6e6e",
}
_CSS_TMPL = """
window, dialog, notebook, notebook > stack { background-color: {win}; color: {text}; }
notebook > header { background-color: {head}; border-bottom: 1px solid {border}; }
notebook > header tab { color: {text2}; padding: 7px 16px; border: none; }
notebook > header tab:checked { color: {text}; box-shadow: inset 0 -2px 0 {accent}; }
label { color: {text}; }
label.dim { color: {text2}; font-size: 92%; }
label.bx-title { font-size: 125%; font-weight: bold; }
label.bx-score { color: {accent}; }
button {
  background-image: none; background-color: {btn}; color: {text};
  border: 1px solid {btn_border}; border-radius: 6px; padding: 5px 12px;
  box-shadow: none; text-shadow: none;
}
button:hover { background-color: {btn_hover}; border-color: {accent}; }
button:active, button:checked { background-color: {accent_soft}; }
button:disabled { color: {disabled}; background-color: {win}; }
button.suggested-action { background-color: {accent}; border-color: {accent}; color: #ffffff; font-weight: bold; }
button.suggested-action:hover { opacity: 0.92; }
button.suggested-action:disabled { background-color: {btn}; color: {disabled}; }
.card { background-color: {card}; border: 1px solid {border}; border-radius: 10px; padding: 12px; }
expander title label, expander label { color: {text2}; }
textview, textview text { background-color: {log_bg}; color: {text}; caret-color: {text}; }
scrolledwindow { border: 1px solid {border}; border-radius: 6px; }
checkbutton { color: {text}; }
separator { background-color: {border}; }
button:focus, entry:focus, checkbutton:focus, radio:focus, switch:focus, combobox:focus,
notebook tab:focus, row:focus, treeview:focus, iconview:focus, textview:focus {
  outline: 2px solid {accent_soft}; outline-offset: -2px;
}
"""


def detect_mode() -> str:
    """'light' | 'dark' — đọc theme GTK hiện tại (mặc định SÁNG như hệ điều hành)."""
    try:
        import gi
        gi.require_version("Gtk", "3.0")
        from gi.repository import Gtk
        theme = (Gtk.Settings.get_default().get_property("gtk-theme-name") or "").lower()
        return "dark" if "dark" in theme else "light"
    except Exception:
        return "light"


def palette(mode: str = None) -> dict:
    return _CSS_DARK if (mode or detect_mode()) == "dark" else _CSS_LIGHT


def load_css(extra_css: str = "") -> None:
    """Nạp CSS Sáng/Tối cho toàn màn hình — các app GỌI MỘT LẦN lúc khởi tạo.
    extra_css: CSS riêng của app — CŨNG được format với palette (dùng {win}, {text},
    {accent}...) để màu đồng bộ tự động với Sáng/Tối, không hardcode."""
    try:
        import gi
        gi.require_version("Gtk", "3.0")
        from gi.repository import Gdk, Gtk
        pal = palette()
        css = _CSS_TMPL.format(**pal)
        if extra_css:
            css += "\n" + extra_css.format(**pal)
        provider = Gtk.CssProvider()
        provider.load_from_data(css.encode("utf-8"))
        screen = Gdk.Screen.get_default()
        if screen is not None:
            Gtk.StyleContext.add_provider_for_screen(
                screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_USER)
    except Exception:
        pass


def build_toast(ms: int = 4500):
    """Tạo (revealer, toast_fn) — CALLER tự gắn revealer vào Gtk.Overlay có sẵn của mình
    bằng add_overlay(rev) (không bao giờ window.add() mù trên cửa sổ đã có con —
    Gtk sẽ báo 'Can't add second child'). Cửa sổ cần bọc Gtk.Overlay như BytwX Center."""
    import gi
    gi.require_version("Gtk", "3.0")
    from gi.repository import GLib, Gtk

    rev = Gtk.Revealer()
    rev.set_transition_type(Gtk.RevealerTransitionType.SLIDE_UP)
    rev.set_halign(Gtk.Align.CENTER)
    rev.set_valign(Gtk.Align.END)
    lbl = Gtk.Label()
    lbl.set_line_wrap(True)
    lbl.set_max_width_chars(70)
    lbl.get_style_context().add_class("bx-toast")
    rev.add(lbl)
    rev.set_reveal_child(False)

    def toast(msg: str):
        lbl.set_text(msg)
        rev.set_reveal_child(True)
        GLib.timeout_add(ms, lambda: (rev.set_reveal_child(False), False)[1])

    return rev, toast
