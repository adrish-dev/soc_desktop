import tkinter as tk
from tkinter import messagebox
from theme import PALETTE, FONTS


class SOCMissionApp:
    """Interactive SOC Incident Investigation Challenge."""

    def __init__(self, parent):
        self.parent = parent
        self._build_ui()

    def _build_ui(self):
        tk.Label(
            self.parent, text="ACTIVE INCIDENT: IR-2026-094",
            bg=PALETTE["bg_window"], fg=PALETTE["accent_red"], font=FONTS["title"]
        ).pack(anchor="w")

        tk.Label(
            self.parent,
            text="Use SOC Terminal (cat auth.log / notes.md) and Cipher Lab to answer the triage questions below:",
            bg=PALETTE["bg_window"], fg=PALETTE["fg_secondary"], font=FONTS["ui"]
        ).pack(anchor="w", pady=(2, 10))

        card = tk.Frame(self.parent, bg=PALETTE["bg_card"], padx=14, pady=14)
        card.pack(fill="both", expand=True)

        tk.Label(card, text="1. Attacker IPv4 Address (from auth.log):", bg=PALETTE["bg_card"], fg="white", font=FONTS["ui_bold"]).pack(anchor="w")
        self.ip_entry = tk.Entry(card, bg=PALETTE["bg_input"], fg="white", font=FONTS["mono"], relief="flat", bd=6)
        self.ip_entry.pack(fill="x", pady=(4, 12))

        tk.Label(card, text="2. Decoded Secret Message (from notes.md):", bg=PALETTE["bg_card"], fg="white", font=FONTS["ui_bold"]).pack(anchor="w")
        self.msg_entry = tk.Entry(card, bg=PALETTE["bg_input"], fg="white", font=FONTS["mono"], relief="flat", bd=6)
        self.msg_entry.pack(fill="x", pady=(4, 12))

        self.status_lbl = tk.Label(card, text="Status: Awaiting Analyst Submission", bg=PALETTE["bg_card"], fg=PALETTE["accent_yellow"], font=FONTS["ui_bold"])
        self.status_lbl.pack(anchor="w", pady=(4, 10))

        tk.Button(
            card, text="Verify Incident Findings", command=self.verify,
            bg=PALETTE["accent_green"], fg="#101218", font=FONTS["ui_bold"], relief="flat", padx=16, pady=6
        ).pack(anchor="w")

    def verify(self):
        ip_ok = self.ip_entry.get().strip() == "185.220.101.44"
        msg_ok = self.msg_entry.get().strip().upper() == "THE ATTACK STARTS AT MIDNIGHT"
        if ip_ok and msg_ok:
            self.status_lbl.config(text="Status: INCIDENT RESOLVED — IOCs Verified!", fg=PALETTE["accent_green"])
            messagebox.showinfo("Mission Complete", "Excellent work! Both the attacker IP and decoded C2 message are verified.")
        else:
            self.status_lbl.config(text="Status: Incomplete or incorrect findings. Check auth.log & notes.md.", fg=PALETTE["accent_red"])
