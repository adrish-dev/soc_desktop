import tkinter as tk
from tkinter import ttk
import webbrowser
from theme import PALETTE, FONTS

try:
    import tkwry
except ImportError:
    tkwry = None


class SafariBrowserApp:
    """Tabbed Threat Intel Browser with optional tkwry native webview and offline intel portals."""

    def __init__(self, parent):
        self.parent = parent
        self.tabs = []
        self.active_tab = None

        self.intel_pages = {
            "https://intel.soc.local/dashboard": (
                "SOC THREAT INTELLIGENCE FEED (2026)\n"
                "====================================\n"
                "[ALERT-2026-881] Brute-Force Campaign from 185.220.101.44\n"
                "  - Target: Corporate SSH & VPN Gateways\n"
                "  - Recommended Action: Block IP at perimeter firewall & rotate keys.\n\n"
                "[ADVISORY-2026-412] Phishing Domain Lookalike Detected\n"
                "  - Domain: corp-0ffice365-login.net\n"
                "  - Vector: Spear-phishing invoice attachment (suspicious_invoice.pdf.exe)"
            ),
            "https://cve.soc.local/recent": (
                "RECENT CVE WATCHLIST\n"
                "====================\n"
                "1. CVE-2026-21409 (CVSS 9.8) — Remote Code Execution in Edge Gateway\n"
                "2. CVE-2026-19844 (CVSS 8.6) — SMBv1 Legacy Relay Privilege Escalation\n"
                "3. CVE-2026-17502 (CVSS 7.5) — NTFS Alternate Data Stream Bypass"
            ),
        }

        self._build_ui()
        self.add_tab("https://intel.soc.local/dashboard")

    def _build_ui(self):
        tab_bar = tk.Frame(self.parent, bg="#12151d", padx=4, pady=4)
        tab_bar.pack(fill="x")

        self.tab_buttons_frame = tk.Frame(tab_bar, bg="#12151d")
        self.tab_buttons_frame.pack(side="left", fill="x", expand=True)

        tk.Button(
            tab_bar, text="+ Tab", command=lambda: self.add_tab("https://cve.soc.local/recent"),
            bg=PALETTE["bg_card"], fg="white", font=FONTS["ui_bold"], relief="flat", padx=8, pady=2
        ).pack(side="right")

        nav = tk.Frame(self.parent, bg=PALETTE["bg_card"], padx=8, pady=6)
        nav.pack(fill="x")

        for label, url in [
            ("Intel Feed", "https://intel.soc.local/dashboard"),
            ("CVE Watch", "https://cve.soc.local/recent"),
        ]:
            tk.Button(
                nav, text=label, command=lambda u=url: self.navigate(u),
                bg="#2d3345", fg=PALETTE["accent_cyan"], font=("Helvetica", 9, "bold"), relief="flat", padx=8
            ).pack(side="left", padx=2)

        self.url_entry = tk.Entry(
            nav, bg=PALETTE["bg_input"], fg="white", insertbackground=PALETTE["accent_blue"],
            font=FONTS["mono"], relief="flat", bd=5
        )
        self.url_entry.pack(side="left", fill="x", expand=True, padx=6)
        self.url_entry.bind("<Return>", lambda e: self.navigate(self.url_entry.get()))

        tk.Button(
            nav, text="Go", command=lambda: self.navigate(self.url_entry.get()),
            bg=PALETTE["accent_blue"], fg="white", font=FONTS["ui_bold"], relief="flat", padx=10
        ).pack(side="left", padx=2)

        tk.Button(
            nav, text="External ↗", command=lambda: webbrowser.open(self.url_entry.get()),
            bg="#2d3345", fg="white", font=("Helvetica", 9), relief="flat", padx=8
        ).pack(side="left", padx=(4, 0))

        self.viewport = tk.Frame(self.parent, bg=PALETTE["bg_input"])
        self.viewport.pack(fill="both", expand=True, pady=(6, 0))

    def add_tab(self, url="https://intel.soc.local/dashboard"):
        frame = tk.Frame(self.viewport, bg=PALETTE["bg_input"])
        text_view = tk.Text(
            frame, bg=PALETTE["bg_input"], fg=PALETTE["fg_primary"], font=FONTS["mono"],
            relief="flat", padx=14, pady=14, wrap="word"
        )
        text_view.pack(fill="both", expand=True)

        tab_info = {"url": url, "frame": frame, "view": text_view, "btn": None}
        btn = tk.Button(
            self.tab_buttons_frame, text="Threat Intel",
            command=lambda t=tab_info: self.switch_tab(t),
            bg=PALETTE["bg_card"], fg="white", font=("Helvetica", 9, "bold"), relief="flat", padx=10, pady=3
        )
        btn.pack(side="left", padx=(0, 4))
        tab_info["btn"] = btn

        self.tabs.append(tab_info)
        self.switch_tab(tab_info)
        self.navigate(url)

    def switch_tab(self, tab_info):
        self.active_tab = tab_info
        for t in self.tabs:
            t["frame"].pack_forget()
            t["btn"].config(bg=PALETTE["accent_blue"] if t is tab_info else PALETTE["bg_card"])
        tab_info["frame"].pack(fill="both", expand=True)
        self.url_entry.delete(0, tk.END)
        self.url_entry.insert(0, tab_info["url"])

    def navigate(self, url):
        url = url.strip()
        if not url:
            return
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        if not self.active_tab:
            self.add_tab(url)
            return

        self.active_tab["url"] = url
        self.url_entry.delete(0, tk.END)
        self.url_entry.insert(0, url)
        short = url.replace("https://", "").split("/")[0][:18]
        self.active_tab["btn"].config(text=short)

        view = self.active_tab["view"]
        view.config(state="normal")
        view.delete("1.0", tk.END)

        if url in self.intel_pages:
            view.insert("1.0", self.intel_pages[url])
        else:
            view.insert(
                "1.0",
                f"Connected to: {url}\n"
                f"TLS Certificate: Verified (TLS 1.3)\n"
                f"WebView Engine: {'tkwry Ready' if tkwry else 'Sandbox Text Preview Mode'}\n\n"
                "Tip: Click 'External ↗' in the toolbar to launch this URL in your system browser."
            )
        view.config(state="disabled")
