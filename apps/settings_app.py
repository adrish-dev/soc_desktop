import tkinter as tk
from tkinter import ttk, messagebox
from theme import PALETTE, FONTS


class WindowsSettingsApp:
    """Tabbed Windows-style Settings application for system, NTFS, security, and shell options."""

    def __init__(self, parent, on_apply_settings=None):
        self.parent = parent
        self.top_win = parent.winfo_toplevel()
        self.on_apply_settings = on_apply_settings

        self.hostname_var = tk.StringVar(value="SOC-WIN11-NODE01")
        self.threat_level_var = tk.StringVar(value="ELEVATED")
        self.ntfs_compression_var = tk.BooleanVar(value=True)
        self.ntfs_indexing_var = tk.BooleanVar(value=True)
        self.ntfs_shadow_copy_var = tk.BooleanVar(value=True)
        self.firewall_var = tk.BooleanVar(value=True)
        self.edr_realtime_var = tk.BooleanVar(value=True)
        self.smbv1_disabled_var = tk.BooleanVar(value=True)
        self.win_shell_mode_var = tk.BooleanVar(value=True)
        self.snap_assist_var = tk.BooleanVar(value=True)

        self._build_ui()

    def _build_ui(self):
        style = ttk.Style()
        style.configure("WinSettings.TNotebook", background=PALETTE["bg_window"], borderwidth=0)
        style.configure(
            "WinSettings.TNotebook.Tab",
            background=PALETTE["bg_card"],
            foreground=PALETTE["fg_secondary"],
            padding=[14, 8],
            font=FONTS["ui_bold"],
        )
        style.map(
            "WinSettings.TNotebook.Tab",
            background=[("selected", PALETTE["accent_blue"])],
            foreground=[("selected", "white")],
        )

        tk.Label(
            self.parent,
            text="Windows Settings & SOC Policy",
            bg=PALETTE["bg_window"],
            fg=PALETTE["fg_primary"],
            font=("Helvetica", 15, "bold"),
        ).pack(anchor="w", pady=(0, 8))

        notebook = ttk.Notebook(self.parent, style="WinSettings.TNotebook")
        notebook.pack(fill="both", expand=True)

        tab_sys = tk.Frame(notebook, bg=PALETTE["bg_window"], padx=14, pady=14)
        tab_ntfs = tk.Frame(notebook, bg=PALETTE["bg_window"], padx=14, pady=14)
        tab_sec = tk.Frame(notebook, bg=PALETTE["bg_window"], padx=14, pady=14)
        tab_shell = tk.Frame(notebook, bg=PALETTE["bg_window"], padx=14, pady=14)

        notebook.add(tab_sys, text="System")
        notebook.add(tab_ntfs, text="NTFS & Storage")
        notebook.add(tab_sec, text="Security & Firewall")
        notebook.add(tab_shell, text="Windows Shell")

        self._build_system_tab(tab_sys)
        self._build_ntfs_tab(tab_ntfs)
        self._build_security_tab(tab_sec)
        self._build_shell_tab(tab_shell)

        footer = tk.Frame(self.parent, bg=PALETTE["bg_window"], pady=8)
        footer.pack(fill="x")

        tk.Button(
            footer,
            text="Apply Settings",
            command=self.apply_all,
            bg=PALETTE["accent_blue"],
            fg="white",
            font=FONTS["ui_bold"],
            relief="flat",
            padx=16,
            pady=6,
        ).pack(side="right")

    def _card(self, parent):
        c = tk.Frame(parent, bg=PALETTE["bg_card"], padx=14, pady=12)
        c.pack(fill="x", pady=6)
        return c

    def _build_system_tab(self, parent):
        c1 = self._card(parent)
        tk.Label(c1, text="Device Name (NetBIOS / Hostname)", bg=PALETTE["bg_card"], fg=PALETTE["fg_primary"], font=FONTS["ui_bold"]).pack(anchor="w")
        tk.Entry(c1, textvariable=self.hostname_var, font=FONTS["mono"], bg=PALETTE["bg_input"], fg="white", relief="flat", bd=6).pack(fill="x", pady=(6, 0))

        c2 = self._card(parent)
        tk.Label(c2, text="SOC Threat Posture Level", bg=PALETTE["bg_card"], fg=PALETTE["fg_primary"], font=FONTS["ui_bold"]).pack(anchor="w")
        ttk.Combobox(
            c2,
            textvariable=self.threat_level_var,
            values=["LOW", "GUARDED", "ELEVATED", "HIGH", "CRITICAL"],
            state="readonly",
        ).pack(anchor="w", pady=(6, 0))

    def _build_ntfs_tab(self, parent):
        c1 = self._card(parent)
        tk.Label(c1, text="NTFS Volume C: (OS_NTFS — 4096-byte clusters)", bg=PALETTE["bg_card"], fg=PALETTE["accent_cyan"], font=FONTS["ui_bold"]).pack(anchor="w", pady=(0, 6))
        tk.Checkbutton(c1, text="Enable NTFS Transparent File Compression", variable=self.ntfs_compression_var, bg=PALETTE["bg_card"], fg="white", selectcolor=PALETTE["bg_input"], activebackground=PALETTE["bg_card"]).pack(anchor="w", pady=2)
        tk.Checkbutton(c1, text="Enable NTFS Content & Metadata Indexing", variable=self.ntfs_indexing_var, bg=PALETTE["bg_card"], fg="white", selectcolor=PALETTE["bg_input"], activebackground=PALETTE["bg_card"]).pack(anchor="w", pady=2)
        tk.Checkbutton(c1, text="Enable Volume Shadow Copy (VSS) Forensics Snapshots", variable=self.ntfs_shadow_copy_var, bg=PALETTE["bg_card"], fg="white", selectcolor=PALETTE["bg_input"], activebackground=PALETTE["bg_card"]).pack(anchor="w", pady=2)

    def _build_security_tab(self, parent):
        c1 = self._card(parent)
        tk.Label(c1, text="Endpoint & Network Hardening", bg=PALETTE["bg_card"], fg=PALETTE["accent_green"], font=FONTS["ui_bold"]).pack(anchor="w", pady=(0, 6))
        tk.Checkbutton(c1, text="Windows Defender / SOC Host Firewall Enabled", variable=self.firewall_var, bg=PALETTE["bg_card"], fg="white", selectcolor=PALETTE["bg_input"], activebackground=PALETTE["bg_card"]).pack(anchor="w", pady=2)
        tk.Checkbutton(c1, text="Real-Time Behavioral EDR Monitoring", variable=self.edr_realtime_var, bg=PALETTE["bg_card"], fg="white", selectcolor=PALETTE["bg_input"], activebackground=PALETTE["bg_card"]).pack(anchor="w", pady=2)
        tk.Checkbutton(c1, text="Disable Legacy SMBv1 Protocol (Port 445 Hardening)", variable=self.smbv1_disabled_var, bg=PALETTE["bg_card"], fg="white", selectcolor=PALETTE["bg_input"], activebackground=PALETTE["bg_card"]).pack(anchor="w", pady=2)

    def _build_shell_tab(self, parent):
        c1 = self._card(parent)
        tk.Label(c1, text="Windows Desktop Shell Behavior", bg=PALETTE["bg_card"], fg=PALETTE["accent_yellow"], font=FONTS["ui_bold"]).pack(anchor="w", pady=(0, 6))
        tk.Checkbutton(c1, text="Show Windows Taskbar / Start Strip & Status Telemetry", variable=self.win_shell_mode_var, bg=PALETTE["bg_card"], fg="white", selectcolor=PALETTE["bg_input"], activebackground=PALETTE["bg_card"]).pack(anchor="w", pady=2)
        tk.Checkbutton(c1, text="Enable Window Cascade & Snap Shortcuts", variable=self.snap_assist_var, bg=PALETTE["bg_card"], fg="white", selectcolor=PALETTE["bg_input"], activebackground=PALETTE["bg_card"]).pack(anchor="w", pady=2)

    def apply_all(self):
        payload = {
            "hostname": self.hostname_var.get().strip() or "SOC-WIN11-NODE01",
            "threat_level": self.threat_level_var.get(),
            "firewall": self.firewall_var.get(),
            "edr": self.edr_realtime_var.get(),
            "smbv1_disabled": self.smbv1_disabled_var.get(),
            "win_shell": self.win_shell_mode_var.get(),
        }
        if callable(self.on_apply_settings):
            self.on_apply_settings(payload)
        messagebox.showinfo("Settings Applied", f"Updated {payload['hostname']} | Threat Level: {payload['threat_level']}")
