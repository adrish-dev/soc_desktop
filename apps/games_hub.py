import tkinter as tk
from tkinter import ttk, messagebox
import os
import subprocess
import random
from theme import PALETTE, FONTS


class GamesHubApp:
    """SOC Desktop Games Hub: launches installed PC games or plays built-in mini-games."""

    def __init__(self, parent, open_url_callback=None):
        self.parent = parent
        self.open_url_callback = open_url_callback

        self.game_entries = [
            {
                "name": "Minecraft Launcher",
                "subtitle": "Sandbox block building & survival",
                "accent": PALETTE["accent_green"],
                "web_url": "https://www.minecraft.net",
                "paths": [
                    r"C:\XboxGames\Minecraft Launcher\Content\Minecraft.exe",
                    r"C:\Program Files (x86)\Minecraft Launcher\MinecraftLauncher.exe",
                    "/Applications/Minecraft.app",
                ],
            },
            {
                "name": "Fortnite (Epic Games)",
                "subtitle": "100-player battle royale & creative",
                "accent": PALETTE["accent_purple"],
                "web_url": "https://www.fortnite.com",
                "paths": [
                    r"C:\Program Files\Epic Games\Fortnite\FortniteGame\Binaries\Win64\FortniteClient-Win64-Shipping.exe",
                    r"C:\Program Files (x86)\Epic Games\Launcher\Portal\Binaries\Win64\EpicGamesLauncher.exe",
                    "com.epicgames.launcher://apps/fn%3A4fe75bbc5a674f4f9b356b5c90567da5%3AFortnite?action=launch",
                ],
            },
        ]

        self._build_ui()

    def _build_ui(self):
        style = ttk.Style()
        style.configure("Games.TNotebook", background=PALETTE["bg_window"], borderwidth=0)
        style.configure(
            "Games.TNotebook.Tab",
            background=PALETTE["bg_card"],
            foreground=PALETTE["fg_secondary"],
            padding=[14, 8],
            font=FONTS["ui_bold"],
        )
        style.map(
            "Games.TNotebook.Tab",
            background=[("selected", PALETTE["accent_blue"])],
            foreground=[("selected", "white")],
        )

        tk.Label(
            self.parent,
            text="SOC DESKTOP GAME LAUNCHER & ARCADE",
            bg=PALETTE["bg_window"],
            fg=PALETTE["fg_primary"],
            font=FONTS["title"],
        ).pack(anchor="w", pady=(0, 8))

        notebook = ttk.Notebook(self.parent, style="Games.TNotebook")
        notebook.pack(fill="both", expand=True)

        tab_launcher = tk.Frame(notebook, bg=PALETTE["bg_window"], padx=12, pady=12)
        tab_mine = tk.Frame(notebook, bg=PALETTE["bg_window"], padx=12, pady=12)
        tab_royale = tk.Frame(notebook, bg=PALETTE["bg_window"], padx=12, pady=12)

        notebook.add(tab_launcher, text="Game Launcher")
        notebook.add(tab_mine, text="Block Miner (MC Style)")
        notebook.add(tab_royale, text="Battle Drop (FN Style)")

        self._build_launcher_tab(tab_launcher)
        self._build_block_miner_tab(tab_mine)
        self._build_battle_drop_tab(tab_royale)

    def _build_launcher_tab(self, parent):
        tk.Label(
            parent,
            text="Launch installed games on your system or open their official pages in the browser.",
            bg=PALETTE["bg_window"],
            fg=PALETTE["fg_secondary"],
            font=FONTS["ui"],
        ).pack(anchor="w", pady=(0, 10))

        for entry in self.game_entries:
            card = tk.Frame(parent, bg=PALETTE["bg_card"], padx=14, pady=12)
            card.pack(fill="x", pady=6)

            left = tk.Frame(card, bg=PALETTE["bg_card"])
            left.pack(side="left", fill="x", expand=True)

            tk.Label(
                left, text=entry["name"], bg=PALETTE["bg_card"],
                fg=entry["accent"], font=("Helvetica", 13, "bold")
            ).pack(anchor="w")
            tk.Label(
                left, text=entry["subtitle"], bg=PALETTE["bg_card"],
                fg=PALETTE["fg_secondary"], font=FONTS["ui"]
            ).pack(anchor="w")

            tk.Button(
                card, text="Open Website",
                command=lambda u=entry["web_url"]: self._open_web(u),
                bg="#3a3a3e", fg="white", font=FONTS["ui_bold"],
                relief="flat", padx=10, pady=6
            ).pack(side="right", padx=(6, 0))

            tk.Button(
                card, text="Launch Game",
                command=lambda e=entry: self._launch_installed_game(e),
                bg=entry["accent"], fg="#111113", font=FONTS["ui_bold"],
                relief="flat", padx=12, pady=6
            ).pack(side="right")

    def _open_web(self, url):
        if callable(self.open_url_callback):
            self.open_url_callback(url)
        else:
            messagebox.showinfo("Browser Link", f"URL: {url}")

    def _launch_installed_game(self, entry):
        for target in entry["paths"]:
            if target.startswith(("http://", "https://", "com.epicgames.launcher://")):
                try:
                    os.startfile(target)
                    return
                except Exception:
                    continue
            if os.path.exists(target):
                try:
                    if os.name == "nt":
                        os.startfile(target)
                    elif target.endswith(".app"):
                        subprocess.Popen(["open", target])
                    else:
                        subprocess.Popen([target])
                    return
                except Exception as exc:
                    messagebox.showerror("Launch Error", f"Could not start {entry['name']}:\n{exc}")
                    return

        if messagebox.askyesno(
            "Game Not Found Locally",
            f"Could not find {entry['name']} in default folders.\nOpen {entry['web_url']} in the browser instead?",
        ):
            self._open_web(entry["web_url"])

    def _build_block_miner_tab(self, parent):
        top = tk.Frame(parent, bg=PALETTE["bg_window"])
        top.pack(fill="x", pady=(0, 8))

        self.inv_label = tk.Label(
            top, text="Dirt: 0 | Stone: 0 | Diamond: 0",
            bg=PALETTE["bg_window"], fg=PALETTE["accent_cyan"], font=FONTS["mono_bold"]
        )
        self.inv_label.pack(side="left")

        tk.Button(
            top, text="Regenerate Chunk", command=self._generate_chunk,
            bg=PALETTE["bg_card"], fg="white", font=FONTS["ui_bold"], relief="flat", padx=10, pady=4
        ).pack(side="right")

        self.counts = {"Dirt": 0, "Stone": 0, "Diamond": 0}
        self.grid_frame = tk.Frame(parent, bg=PALETTE["bg_input"], padx=6, pady=6)
        self.grid_frame.pack(expand=True)
        self.block_buttons = []
        self._generate_chunk()

    def _generate_chunk(self):
        for w in self.grid_frame.winfo_children():
            w.destroy()
        self.block_buttons.clear()

        palette_blocks = [
            ("Dirt", "#8b5a2b", "#f5f5f7"),
            ("Stone", "#6e6e73", "#ffffff"),
            ("Diamond", "#32ade6", "#111113"),
        ]
        for r in range(6):
            for c in range(8):
                b_type, bg_col, fg_col = random.choices(palette_blocks, weights=[0.5, 0.35, 0.15])[0]
                btn = tk.Button(
                    self.grid_frame, text=b_type[0], width=5, height=2,
                    bg=bg_col, fg=fg_col, font=FONTS["ui_bold"], relief="raised"
                )
                btn.config(command=lambda b=btn, t=b_type: self._mine_block(b, t))
                btn.grid(row=r, column=c, padx=2, pady=2)
                self.block_buttons.append(btn)

    def _mine_block(self, btn, b_type):
        if btn["state"] == "disabled":
            return
        self.counts[b_type] += 1
        btn.config(text="·", bg="#1c1c1f", fg="#55555a", relief="flat", state="disabled")
        self.inv_label.config(
            text=f"Dirt: {self.counts['Dirt']} | Stone: {self.counts['Stone']} | Diamond: {self.counts['Diamond']}"
        )

    def _build_battle_drop_tab(self, parent):
        self.drop_status = tk.Label(
            parent,
            text="Choose a POI drop zone before the Storm closes!",
            bg=PALETTE["bg_window"], fg=PALETTE["accent_yellow"], font=FONTS["ui_bold"]
        )
        self.drop_status.pack(anchor="w", pady=(0, 10))

        self.drop_result = tk.Label(
            parent, text="", bg=PALETTE["bg_card"], fg=PALETTE["fg_primary"],
            font=FONTS["mono"], padx=12, pady=12, justify="left"
        )
        self.drop_result.pack(fill="x", pady=(12, 0))

        pois = ["Tilted Towers", "Pleasant Park", "Retail Row", "Lazy Lake"]
        row = tk.Frame(parent, bg=PALETTE["bg_window"])
        row.pack(fill="x")

        for poi in pois:
            tk.Button(
                row, text=f"Drop: {poi}",
                command=lambda name=poi: self._simulate_drop(name),
                bg=PALETTE["bg_card"], fg=PALETTE["accent_purple"], font=FONTS["ui_bold"],
                relief="flat", padx=12, pady=10
            ).pack(side="left", padx=4, expand=True, fill="x")

    def _simulate_drop(self, poi):
        loot = random.choice(["Legendary Scar", "Epic Pump Shotgun", "Mini Shield x3", "Chug Jug"])
        placement = random.randint(1, 25)
        elims = random.randint(0, 7)
        outcome = "VICTORY ROYALE!" if placement == 1 else f"Eliminated at #{placement}"
        self.drop_result.config(
            text=f"POI: {poi}\nLoot Found: {loot}\nEliminations: {elims}\nResult: {outcome}",
            fg=PALETTE["accent_green"] if placement == 1 else PALETTE["fg_primary"],
        )
