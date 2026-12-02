import tkinter as tk
import math
import hashlib
from theme import PALETTE, FONTS


def build_password_tool(parent):
    tk.Label(parent, text="Password Entropy & Crack-Time Estimator", bg=PALETTE["bg_window"], fg="white", font=FONTS["title"]).pack(anchor="w", pady=(0, 10))

    card = tk.Frame(parent, bg=PALETTE["bg_card"], padx=14, pady=14)
    card.pack(fill="x")

    tk.Label(card, text="Enter candidate password:", bg=PALETTE["bg_card"], fg=PALETTE["fg_secondary"], font=FONTS["ui_bold"]).pack(anchor="w")
    pw_var = tk.StringVar()
    entry = tk.Entry(card, textvariable=pw_var, font=FONTS["mono"], bg=PALETTE["bg_input"], fg="white", relief="flat", bd=6)
    entry.pack(fill="x", pady=6)

    result_lbl = tk.Label(card, text="Entropy: 0.0 bits | Strength: Empty", bg=PALETTE["bg_card"], fg=PALETTE["accent_cyan"], font=FONTS["mono_bold"], justify="left")
    result_lbl.pack(anchor="w", pady=(6, 0))

    def evaluate(*_):
        pw = pw_var.get()
        if not pw:
            result_lbl.config(text="Entropy: 0.0 bits | Strength: Empty", fg=PALETTE["fg_secondary"])
            return
        pool = 0
        if any(c.islower() for c in pw):
            pool += 26
        if any(c.isupper() for c in pw):
            pool += 26
        if any(c.isdigit() for c in pw):
            pool += 10
        if any(not c.isalnum() for c in pw):
            pool += 32

        entropy = len(pw) * math.log2(max(pool, 1))
        guesses = 2 ** entropy
        seconds = guesses / 1e10  # 10 billion guesses/sec GPU rig

        if seconds < 60:
            t_str = f"{seconds:.2f} seconds"
        elif seconds < 86400:
            t_str = f"{seconds / 3600:.1f} hours"
        elif seconds < 31536000:
            t_str = f"{seconds / 86400:.1f} days"
        else:
            t_str = f"{seconds / 31536000:.1f} years"

        if entropy < 40:
            rating, col = "WEAK", PALETTE["accent_red"]
        elif entropy < 65:
            rating, col = "MODERATE", PALETTE["accent_yellow"]
        else:
            rating, col = "STRONG", PALETTE["accent_green"]

        result_lbl.config(text=f"Entropy: {entropy:.1f} bits | Rating: {rating}\nEst. Offline Crack Time: {t_str}", fg=col)

    pw_var.trace_add("write", evaluate)


def build_cipher_and_hash_tool(parent):
    tk.Label(parent, text="Cryptography & Hash Workbench", bg=PALETTE["bg_window"], fg="white", font=FONTS["title"]).pack(anchor="w", pady=(0, 8))

    card = tk.Frame(parent, bg=PALETTE["bg_card"], padx=14, pady=12)
    card.pack(fill="both", expand=True)

    tk.Label(card, text="Input Text / Ciphertext:", bg=PALETTE["bg_card"], fg=PALETTE["fg_secondary"], font=FONTS["ui_bold"]).pack(anchor="w")
    txt = tk.Text(card, height=4, bg=PALETTE["bg_input"], fg="white", font=FONTS["mono"], relief="flat", padx=8, pady=8)
    txt.pack(fill="x", pady=6)
    txt.insert("1.0", "WKH DWWDFN VWDUWV DW PLGQLJKW")

    ctrl = tk.Frame(card, bg=PALETTE["bg_card"])
    ctrl.pack(fill="x", pady=4)

    tk.Label(ctrl, text="Caesar Shift:", bg=PALETTE["bg_card"], fg="white", font=FONTS["ui"]).pack(side="left")
    shift_var = tk.IntVar(value=3)
    tk.Spinbox(ctrl, from_=-25, to=25, textvariable=shift_var, width=5, bg=PALETTE["bg_input"], fg="white").pack(side="left", padx=6)

    out = tk.Text(card, height=7, bg=PALETTE["bg_input"], fg=PALETTE["accent_green"], font=FONTS["mono"], relief="flat", padx=8, pady=8)
    out.pack(fill="both", expand=True, pady=(8, 0))

    def transform(direction):
        raw = txt.get("1.0", tk.END).rstrip("\n")
        s = shift_var.get() * direction
        res = []
        for ch in raw:
            if "A" <= ch <= "Z":
                res.append(chr((ord(ch) - 65 + s) % 26 + 65))
            elif "a" <= ch <= "z":
                res.append(chr((ord(ch) - 97 + s) % 26 + 97))
            else:
                res.append(ch)
        decoded = "".join(res)
        sha256 = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        md5 = hashlib.md5(raw.encode("utf-8")).hexdigest()
        out.delete("1.0", tk.END)
        out.insert("1.0", f"Result:\n{decoded}\n\nSHA-256: {sha256}\nMD5:     {md5}")

    tk.Button(ctrl, text="Decrypt (-Shift)", command=lambda: transform(-1), bg=PALETTE["accent_blue"], fg="white", font=FONTS["ui_bold"], relief="flat", padx=10).pack(side="left", padx=4)
    tk.Button(ctrl, text="Encrypt (+Shift)", command=lambda: transform(1), bg=PALETTE["accent_purple"], fg="white", font=FONTS["ui_bold"], relief="flat", padx=10).pack(side="left", padx=4)
    transform(-1)
