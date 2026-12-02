import tkinter as tk
from theme import PALETTE, FONTS


class WindowManager:
    """Manages floating Windows/macOS-style application windows inside the desktop OS."""

    def __init__(self, root, app_builders):
        self.root = root
        self.app_builders = app_builders
        self.active_windows = {}
        self._offset_step = 0

    def open_app(self, app_key, title, width=820, height=560):
        if app_key in self.active_windows:
            existing = self.active_windows[app_key]
            if existing.winfo_exists():
                existing.deiconify()
                existing.lift()
                existing.focus_force()
                return existing

        builder = self.app_builders.get(app_key)
        if not builder:
            return None

        win = tk.Toplevel(self.root)
        win.title(title)
        win.configure(bg=PALETTE["bg_window"])
        win.overrideredirect(True)

        offset = (self._offset_step % 6) * 32
        self._offset_step += 1
        win.geometry(f"{width}x{height}+{150 + offset}+{65 + offset}")

        # Custom Window Titlebar (Windows + macOS hybrid controls)
        titlebar = tk.Frame(win, bg="#1d212e", height=32)
        titlebar.pack(side="top", fill="x")
        titlebar.pack_propagate(False)

        # Traffic light dots on left
        dots = tk.Frame(titlebar, bg="#1d212e")
        dots.pack(side="left", padx=10)

        for col, cmd in [
            ("#ff5f56", lambda: self.close_app(app_key)),
            ("#ffbd2e", lambda: win.withdraw()),
            ("#27c93f", lambda: self._toggle_maximize(win, width, height)),
        ]:
            dot = tk.Canvas(dots, width=12, height=12, bg="#1d212e", highlightthickness=0, cursor="hand2")
            dot.create_oval(1, 1, 11, 11, fill=col, outline="")
            dot.pack(side="left", padx=3)
            dot.bind("<Button-1>", lambda e, c=cmd: c())

        lbl_title = tk.Label(titlebar, text=title, bg="#1d212e", fg=PALETTE["fg_primary"], font=FONTS["ui_bold"])
        lbl_title.pack(side="left", padx=10)

        # Windows-style right-side window controls
        win_btns = tk.Frame(titlebar, bg="#1d212e")
        win_btns.pack(side="right")

        tk.Button(
            win_btns, text="—", command=lambda: win.withdraw(),
            bg="#1d212e", fg=PALETTE["fg_secondary"], activebackground="#2c3244",
            relief="flat", width=3, font=FONTS["ui_bold"]
        ).pack(side="left", fill="y")

        tk.Button(
            win_btns, text="□", command=lambda: self._toggle_maximize(win, width, height),
            bg="#1d212e", fg=PALETTE["fg_secondary"], activebackground="#2c3244",
            relief="flat", width=3, font=FONTS["ui_bold"]
        ).pack(side="left", fill="y")

        tk.Button(
            win_btns, text="✕", command=lambda: self.close_app(app_key),
            bg="#1d212e", fg=PALETTE["fg_secondary"], activebackground=PALETTE["accent_red"],
            activeforeground="white", relief="flat", width=3, font=FONTS["ui_bold"]
        ).pack(side="left", fill="y")

        # Drag window support
        def start_drag(e):
            win._drag_x = e.x
            win._drag_y = e.y
            win.lift()

        def do_drag(e):
            if getattr(win, "_is_max", False):
                return
            nx = win.winfo_x() + (e.x - win._drag_x)
            ny = max(28, win.winfo_y() + (e.y - win._drag_y))
            win.geometry(f"+{nx}+{ny}")

        for w in (titlebar, lbl_title):
            w.bind("<ButtonPress-1>", start_drag)
            w.bind("<B1-Motion>", do_drag)
            w.bind("<Double-Button-1>", lambda e: self._toggle_maximize(win, width, height))

        # App Content Body
        body = tk.Frame(win, bg=PALETTE["bg_window"], padx=10, pady=10)
        body.pack(fill="both", expand=True)

        instance = builder(body)
        win._app_instance = instance
        self.active_windows[app_key] = win
        win.lift()
        return win

    def _toggle_maximize(self, win, default_w, default_h):
        if getattr(win, "_is_max", False):
            win.geometry(f"{default_w}x{default_h}+160+70")
            win._is_max = False
        else:
            sw = self.root.winfo_width()
            sh = max(400, self.root.winfo_height() - 120)
            win.geometry(f"{sw - 20}x{sh}+10+32")
            win._is_max = True

    def close_app(self, app_key):
        win = self.active_windows.pop(app_key, None)
        if win and win.winfo_exists():
            win.destroy()
