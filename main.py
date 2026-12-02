import tkinter as tk
from datetime import datetime
import random
from theme import PALETTE, FONTS, draw_rounded_rect, draw_app_icon
from window_manager import WindowManager
from apps.terminal import SOCTerminalApp
from apps.browser import SafariBrowserApp
from apps.security_tools import build_password_tool, build_cipher_and_hash_tool
from apps.mission import SOCMissionApp
from apps.file_explorer import NTFSFileExplorerApp
from apps.settings_app import WindowsSettingsApp
from apps.games_hub import GamesHubApp


class MacOSSOCDesktop:
    def __init__(self, root):
        self.root = root
        self.root.title("macOS Sequoia // SOC Desktop OS")
        self.root.geometry("1280x820")
        self.root.configure(bg=PALETTE["bg_desktop"])

        self.selected_icon = None
        self.desktop_icons = []

        app_builders = {
            "terminal": lambda p: SOCTerminalApp(p),
            "browser": lambda p: SafariBrowserApp(p),
            "password": build_password_tool,
            "cipher": build_cipher_and_hash_tool,
            "mission": lambda p: SOCMissionApp(p),
            "explorer": lambda p: NTFSFileExplorerApp(p),
            "settings": lambda p: WindowsSettingsApp(p, on_apply_settings=self._apply_system_settings),
            "games": lambda p: GamesHubApp(p, open_url_callback=self._open_url_in_browser),
        }
        self.wm = WindowManager(self.root, app_builders)

        self.build_menubar()
        self.build_desktop()
        self.build_dock()
        self.update_status_bar()

        # Launch Mission app on startup
        self.root.after(200, lambda: self.wm.open_app("mission", "SOC Live Incident Challenge", 740, 500))

    def _open_url_in_browser(self, url):
        win = self.wm.open_app("browser", "Safari — Threat Intel Browser", 880, 620)
        if win and hasattr(win, "_app_instance"):
            win._app_instance.navigate(url)

    # ==========================================
    # INTERACTIVE TOP STATUS BAR
    # ==========================================
    def build_menubar(self):
        bar = tk.Frame(self.root, bg=PALETTE["bg_menubar"], height=28)
        bar.pack(side="top", fill="x")
        bar.pack_propagate(False)

        menus = [
            ("", self.show_apple_menu),
            ("Finder", self.arrange_desktop_icons),
            ("Terminal", lambda: self.wm.open_app("terminal", "SOC Terminal — zsh", 760, 520)),
            ("Safari", lambda: self.wm.open_app("browser", "Safari — Threat Intel Browser", 880, 620)),
            ("NTFS Explorer", lambda: self.wm.open_app("explorer", "NTFS File Explorer", 920, 620)),
            ("Settings", lambda: self.wm.open_app("settings", "Windows Settings & SOC Policy", 760, 540)),
            ("Games", lambda: self.wm.open_app("games", "SOC Desktop Games Hub", 780, 540)),
            ("Window", self.cascade_windows),
        ]
        for label, cmd in menus:
            btn = tk.Button(
                bar, text=label, command=cmd, bg=PALETTE["bg_menubar"], fg=PALETTE["fg_primary"],
                activebackground=PALETTE["accent_blue"], activeforeground="white",
                font=FONTS["ui_bold"] if label in ("", "Finder") else FONTS["ui"],
                relief="flat", bd=0, padx=10
            )
            btn.pack(side="left", fill="y")

        self.clock_lbl = tk.Label(bar, text="", bg=PALETTE["bg_menubar"], fg=PALETTE["fg_primary"], font=FONTS["ui_bold"])
        self.clock_lbl.pack(side="right", padx=12)

        self.net_lbl = tk.Label(bar, text="NET: 1.2 Gbps ▲▼", bg=PALETTE["bg_menubar"], fg=PALETTE["accent_green"], font=FONTS["mono"])
        self.net_lbl.pack(side="right", padx=10)

        self.threat_lbl = tk.Label(bar, text="THREAT LEVEL: ELEVATED", bg=PALETTE["bg_menubar"], fg=PALETTE["accent_yellow"], font=FONTS["ui_bold"])
        self.threat_lbl.pack(side="right", padx=10)

    def update_status_bar(self):
        now = datetime.now().strftime("%a %b %d  %I:%M:%S %p")
        self.clock_lbl.config(text=now)
        down = random.randint(12, 94)
        up = random.randint(4, 28)
        self.net_lbl.config(text=f"↓{down}MB/s ↑{up}MB/s")
        self.root.after(1000, self.update_status_bar)

    def show_apple_menu(self):
        menu = tk.Menu(self.root, tearoff=0, bg=PALETTE["bg_card"], fg="white", activebackground=PALETTE["accent_blue"])
        menu.add_command(label="About This SOC Node", command=lambda: self.wm.open_app("terminal", "System Info", 680, 440))
        menu.add_command(label="System Settings...", command=lambda: self.wm.open_app("settings", "Windows Settings & SOC Policy", 760, 540))
        menu.add_separator()
        menu.add_command(label="Clean Up Desktop Icons", command=self.arrange_desktop_icons)
        menu.add_command(label="Shut Down SOC OS", command=self.root.quit)
        menu.tk_popup(12, 30)

    def cascade_windows(self):
        for idx, win in enumerate(self.wm.active_windows.values()):
            win.deiconify()
            win.lift()
            win.geometry(f"+{120 + idx * 35}+{55 + idx * 35}")

    def _apply_system_settings(self, cfg):
        self.root.title(f"{cfg['hostname']} // SOC Desktop OS")
        level = cfg["threat_level"]
        color_map = {
            "LOW": PALETTE["accent_green"],
            "GUARDED": PALETTE["accent_cyan"],
            "ELEVATED": PALETTE["accent_yellow"],
            "HIGH": PALETTE["accent_red"],
            "CRITICAL": PALETTE["accent_purple"],
        }
        color = color_map.get(level, PALETTE["accent_yellow"])
        self.threat_lbl.config(text=f"THREAT LEVEL: {level}", fg=color)

    # ==========================================
    # INTERACTIVE DESKTOP (LEFT/RIGHT CLICK + DRAG)
    # ==========================================
    def build_desktop(self):
        self.desktop = tk.Canvas(self.root, bg=PALETTE["bg_desktop"], highlightthickness=0)
        self.desktop.pack(fill="both", expand=True)

        self.desktop.create_oval(820, 40, 1420, 620, fill="#261738", outline="")
        self.desktop.create_oval(60, 280, 660, 860, fill="#112238", outline="")

        self.desktop.bind("<Button-1>", lambda e: self.select_icon(None))
        self.desktop.bind("<Button-3>", self.show_desktop_context_menu)
        self.desktop.bind("<Button-2>", self.show_desktop_context_menu)

        apps = [
            ("SOC Terminal", "terminal", PALETTE["accent_green"], "terminal", "SOC Terminal — zsh"),
            ("Safari Intel", "globe", PALETTE["accent_blue"], "browser", "Safari — Threat Intel Browser"),
            ("NTFS Explorer", "folder", PALETTE["accent_cyan"], "explorer", "NTFS File Explorer"),
            ("Settings", "settings", PALETTE["accent_purple"], "settings", "Windows Settings & SOC Policy"),
            ("Games Hub", "gamepad", PALETTE["accent_yellow"], "games", "SOC Desktop Games Hub"),
            ("Crack Calc", "key", PALETTE["accent_cyan"], "password", "Password Entropy Simulator"),
            ("Cipher Lab", "lock", PALETTE["accent_purple"], "cipher", "Cryptography & Hash Workbench"),
            ("SOC Mission", "shield", PALETTE["accent_red"], "mission", "SOC Live Incident Challenge"),
        ]

        for idx, (title, icon_type, color, key, win_title) in enumerate(apps):
            col = idx // 5
            row = idx % 5
            self.create_desktop_icon(40 + col * 115, 35 + row * 112, title, icon_type, color, key, win_title)

    def create_desktop_icon(self, x, y, title, icon_type, color, app_key, win_title):
        frm = tk.Frame(self.desktop, bg=PALETTE["bg_desktop"], padx=4, pady=4, cursor="hand2")
        frm.place(x=x, y=y, width=96, height=98)

        canvas = tk.Canvas(frm, width=56, height=56, bg=PALETTE["bg_desktop"], highlightthickness=0)
        canvas.pack(pady=(2, 4))
        draw_app_icon(canvas, icon_type, 56, color)

        lbl = tk.Label(frm, text=title, bg=PALETTE["bg_desktop"], fg="white", font=FONTS["ui"], wraplength=88)
        lbl.pack()

        icon_meta = {"frame": frm, "canvas": canvas, "label": lbl, "key": app_key, "title": win_title}
        self.desktop_icons.append(icon_meta)

        def on_press(e):
            self.select_icon(icon_meta)
            frm._drag_x = e.x
            frm._drag_y = e.y

        def on_drag(e):
            nx = max(10, frm.winfo_x() + (e.x - frm._drag_x))
            ny = max(10, frm.winfo_y() + (e.y - frm._drag_y))
            frm.place(x=nx, y=ny)

        def on_double(e):
            self.wm.open_app(app_key, win_title)

        def on_right_click(e):
            self.select_icon(icon_meta)
            menu = tk.Menu(self.root, tearoff=0, bg=PALETTE["bg_card"], fg="white", activebackground=PALETTE["accent_blue"])
            menu.add_command(label=f"Open {title}", command=lambda: self.wm.open_app(app_key, win_title))
            menu.add_command(label="Reset Icon Position", command=self.arrange_desktop_icons)
            menu.tk_popup(e.x_root, e.y_root)

        for w in (frm, canvas, lbl):
            w.bind("<ButtonPress-1>", on_press)
            w.bind("<B1-Motion>", on_drag)
            w.bind("<Double-Button-1>", on_double)
            w.bind("<Button-3>", on_right_click)
            w.bind("<Button-2>", on_right_click)

    def select_icon(self, target):
        for item in self.desktop_icons:
            is_sel = item == target
            bg = "#2c3e50" if is_sel else PALETTE["bg_desktop"]
            lbl_bg = PALETTE["accent_blue"] if is_sel else PALETTE["bg_desktop"]
            item["frame"].config(bg=bg)
            item["canvas"].config(bg=bg)
            item["label"].config(bg=lbl_bg)
        self.selected_icon = target

    def arrange_desktop_icons(self):
        for idx, item in enumerate(self.desktop_icons):
            col = idx // 5
            row = idx % 5
            item["frame"].place(x=40 + col * 115, y=35 + row * 112)

    def show_desktop_context_menu(self, event):
        menu = tk.Menu(self.root, tearoff=0, bg=PALETTE["bg_card"], fg="white", activebackground=PALETTE["accent_blue"])
        menu.add_command(label="Open SOC Terminal", command=lambda: self.wm.open_app("terminal", "SOC Terminal — zsh"))
        menu.add_command(label="Open Safari Browser", command=lambda: self.wm.open_app("browser", "Safari — Threat Intel Browser"))
        menu.add_command(label="Open NTFS Explorer", command=lambda: self.wm.open_app("explorer", "NTFS File Explorer"))
        menu.add_command(label="Open Settings", command=lambda: self.wm.open_app("settings", "Windows Settings & SOC Policy"))
        menu.add_command(label="Open Games Hub", command=lambda: self.wm.open_app("games", "SOC Desktop Games Hub"))
        menu.add_separator()
        menu.add_command(label="Clean Up Icons", command=self.arrange_desktop_icons)
        menu.add_command(label="Cascade Open Windows", command=self.cascade_windows)
        menu.tk_popup(event.x_root, event.y_root)

    # ==========================================
    # ANIMATED GLASS DOCK
    # ==========================================
    def build_dock(self):
        dock_wrap = tk.Frame(self.root, bg=PALETTE["bg_desktop"], height=94)
        dock_wrap.place(relx=0.5, rely=0.985, anchor="s")

        dock_w = 500
        dock_canvas = tk.Canvas(dock_wrap, width=dock_w, height=82, bg=PALETTE["bg_desktop"], highlightthickness=0)
        dock_canvas.pack()
        draw_rounded_rect(dock_canvas, 2, 6, dock_w - 2, 80, 22, fill=PALETTE["bg_dock"], outline="#3f3f44", width=1.5)

        items = [
            ("terminal", PALETTE["accent_green"], "terminal", "SOC Terminal — zsh"),
            ("globe", PALETTE["accent_blue"], "browser", "Safari — Threat Intel Browser"),
            ("folder", PALETTE["accent_cyan"], "explorer", "NTFS File Explorer"),
            ("settings", PALETTE["accent_purple"], "settings", "Windows Settings & SOC Policy"),
            ("gamepad", PALETTE["accent_yellow"], "games", "SOC Desktop Games Hub"),
            ("key", PALETTE["accent_cyan"], "password", "Password Entropy Simulator"),
            ("shield", PALETTE["accent_red"], "mission", "SOC Live Incident Challenge"),
        ]

        total_w = len(items) * 66
        start_x = max(16, (dock_w - total_w) // 2)
        for idx, (icon_type, color, key, title) in enumerate(items):
            x_pos = start_x + idx * 66
            c = tk.Canvas(dock_wrap, width=52, height=52, bg=PALETTE["bg_dock"], highlightthickness=0, cursor="hand2")
            c.place(x=x_pos, y=16)
            draw_app_icon(c, icon_type, 52, color)

            c.bind("<Enter>", lambda e, widget=c, base_x=x_pos: self._animate_dock_icon(widget, base_x, 6))
            c.bind("<Leave>", lambda e, widget=c, base_x=x_pos: self._animate_dock_icon(widget, base_x, 16))
            c.bind("<Button-1>", lambda e, k=key, t=title, w=c, bx=x_pos: self._bounce_and_open(w, bx, k, t))

    def _animate_dock_icon(self, widget, x, target_y):
        curr_y = widget.winfo_y()
        if curr_y == target_y:
            return
        step = -2 if target_y < curr_y else 2
        next_y = target_y if abs(target_y - curr_y) <= 2 else curr_y + step
        widget.place(x=x, y=next_y)
        self.root.after(12, lambda: self._animate_dock_icon(widget, x, target_y))

    def _bounce_and_open(self, widget, x, app_key, title):
        self._animate_dock_icon(widget, x, 0)
        self.root.after(110, lambda: self._animate_dock_icon(widget, x, 16))
        self.wm.open_app(app_key, title)


if __name__ == "__main__":
    root = tk.Tk()
    app = MacOSSOCDesktop(root)
    root.mainloop()
