import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from theme import PALETTE, FONTS


class ExplorerTab:
    def __init__(self, tab_id, path="C:\\"):
        self.tab_id = tab_id
        self.path = path
        self.history = [path]
        self.history_idx = 0
        self.frame = None
        self.tab_btn = None
        self.close_btn = None
        self.pill = None
        self.tree = None

    def record(self, path):
        if not path:
            return
        if self.history and self.history[self.history_idx] == path:
            self.path = path
            return
        self.history = self.history[: self.history_idx + 1]
        self.history.append(path)
        self.history_idx = len(self.history) - 1
        self.path = path

    def can_back(self):
        return self.history_idx > 0

    def can_forward(self):
        return 0 <= self.history_idx < len(self.history) - 1

    def back(self):
        if self.can_back():
            self.history_idx -= 1
            self.path = self.history[self.history_idx]
            return self.path
        return None

    def forward(self):
        if self.can_forward():
            self.history_idx += 1
            self.path = self.history[self.history_idx]
            return self.path
        return None


class NTFSFileExplorerApp:
    """Windows-style tabbed File Explorer backed by an in-memory NTFS volume model."""

    def __init__(self, parent):
        self.parent = parent
        self.top_win = parent.winfo_toplevel()
        self.tabs = []
        self.active_tab = None
        self._tab_seq = 0

        self.volume_info = {
            "drive": "C:",
            "label": "OS_NTFS",
            "filesystem": "NTFS",
            "cluster_size": "4096 bytes (4 KB)",
            "total_gb": 512.0,
            "free_gb": 198.4,
            "mft_records": 142890,
        }

        self.ntfs_tree = {
            "C:\\": {
                "type": "dir",
                "modified": "2026-11-28 09:15",
                "attrs": "HS",
                "owner": "NT AUTHORITY\\SYSTEM",
                "acl": "SYSTEM: Full Control | Administrators: Full Control | Users: Read & Execute",
                "children": ["Users", "Windows", "SOC_Investigations", "Program Files"],
            },
            "C:\\Users": {
                "type": "dir",
                "modified": "2026-11-28 09:15",
                "attrs": "D",
                "owner": "NT AUTHORITY\\SYSTEM",
                "acl": "SYSTEM: Full Control | Administrators: Full Control",
                "children": ["Analyst"],
            },
            "C:\\Users\\Analyst": {
                "type": "dir",
                "modified": "2026-11-30 11:02",
                "attrs": "D",
                "owner": "SOC-NODE\\Analyst",
                "acl": "Analyst: Full Control | SYSTEM: Full Control",
                "children": ["Desktop", "Downloads", "case_notes.txt"],
            },
            "C:\\Users\\Analyst\\Desktop": {
                "type": "dir",
                "modified": "2026-11-30 11:05",
                "attrs": "D",
                "owner": "SOC-NODE\\Analyst",
                "acl": "Analyst: Full Control",
                "children": ["incident_playbook.md"],
            },
            "C:\\Users\\Analyst\\Downloads": {
                "type": "dir",
                "modified": "2026-11-30 10:44",
                "attrs": "D",
                "owner": "SOC-NODE\\Analyst",
                "acl": "Analyst: Full Control",
                "children": ["suspicious_invoice.pdf.exe"],
            },
            "C:\\Windows": {
                "type": "dir",
                "modified": "2026-11-20 14:22",
                "attrs": "HS",
                "owner": "NT SERVICE\\TrustedInstaller",
                "acl": "TrustedInstaller: Full Control | SYSTEM: Full Control | Users: Read & Execute",
                "children": ["System32"],
            },
            "C:\\Windows\\System32": {
                "type": "dir",
                "modified": "2026-11-20 14:22",
                "attrs": "HS",
                "owner": "NT SERVICE\\TrustedInstaller",
                "acl": "TrustedInstaller: Full Control | Users: Read & Execute",
                "children": ["drivers", "winevt"],
            },
            "C:\\Windows\\System32\\drivers": {
                "type": "dir",
                "modified": "2026-11-18 08:00",
                "attrs": "S",
                "owner": "NT AUTHORITY\\SYSTEM",
                "acl": "SYSTEM: Full Control | Administrators: Read",
                "children": ["ntfs.sys"],
            },
            "C:\\Windows\\System32\\winevt": {
                "type": "dir",
                "modified": "2026-11-30 12:10",
                "attrs": "D",
                "owner": "NT AUTHORITY\\SYSTEM",
                "acl": "SYSTEM: Full Control | EventLog: Read/Write",
                "children": ["Security.evtx"],
            },
            "C:\\SOC_Investigations": {
                "type": "dir",
                "modified": "2026-11-30 12:30",
                "attrs": "D",
                "owner": "SOC-NODE\\Analyst",
                "acl": "Administrators: Full Control | Analyst: Modify",
                "children": ["iocs_2026.csv", "auth_events.log", "payload.bin"],
            },
            "C:\\Program Files": {
                "type": "dir",
                "modified": "2026-11-22 17:40",
                "attrs": "R",
                "owner": "NT AUTHORITY\\SYSTEM",
                "acl": "SYSTEM: Full Control | Administrators: Full Control | Users: Read & Execute",
                "children": ["SOC_EDR"],
            },
            "C:\\Program Files\\SOC_EDR": {
                "type": "dir",
                "modified": "2026-11-29 19:12",
                "attrs": "D",
                "owner": "NT AUTHORITY\\SYSTEM",
                "acl": "SYSTEM: Full Control | Administrators: Read",
                "children": ["edr_agent.exe"],
            },
            "C:\\Users\\Analyst\\case_notes.txt": {
                "type": "file",
                "size": "18 KB",
                "modified": "2026-11-30 11:02",
                "attrs": "A",
                "owner": "SOC-NODE\\Analyst",
                "acl": "Analyst: Full Control | SYSTEM: Full Control",
                "ads": ["Zone.Identifier ($DATA)"],
                "content": "Shift-3 cipher decoded: THE ATTACK STARTS AT MIDNIGHT.\nFlagged host: 185.220.101.44",
            },
            "C:\\Users\\Analyst\\Desktop\\incident_playbook.md": {
                "type": "file",
                "size": "42 KB",
                "modified": "2026-11-30 08:15",
                "attrs": "A",
                "owner": "SOC-NODE\\Analyst",
                "acl": "Analyst: Read/Write | Administrators: Full Control",
                "ads": [],
                "content": "# Ransomware & Intrusion Playbook\n1. Isolate host on VLAN.\n2. Capture MFT & Security.evtx.\n3. Check NTFS Alternate Data Streams.",
            },
            "C:\\Users\\Analyst\\Downloads\\suspicious_invoice.pdf.exe": {
                "type": "file",
                "size": "1.4 MB",
                "modified": "2026-11-30 10:44",
                "attrs": "AH",
                "owner": "SOC-NODE\\Analyst",
                "acl": "Analyst: Read & Execute",
                "ads": ["Zone.Identifier (HostUrl=https://phish-drop.example/inv)"],
                "content": "[BINARY EXECUTABLE HEADER MZ - QUARANTINED CANDIDATE]",
            },
            "C:\\Windows\\System32\\drivers\\ntfs.sys": {
                "type": "file",
                "size": "2.8 MB",
                "modified": "2026-11-18 08:00",
                "attrs": "RHS",
                "owner": "NT SERVICE\\TrustedInstaller",
                "acl": "TrustedInstaller: Full Control | SYSTEM: Read & Execute",
                "ads": [],
                "content": "[NTFS Kernel File System Driver - Signed]",
            },
            "C:\\Windows\\System32\\winevt\\Security.evtx": {
                "type": "file",
                "size": "64.0 MB",
                "modified": "2026-11-30 12:55",
                "attrs": "AS",
                "owner": "NT AUTHORITY\\SYSTEM",
                "acl": "SYSTEM: Full Control | Administrators: Read",
                "ads": [],
                "content": "EventID 4625: Failed Logon from 185.220.101.44\nEventID 4624: Successful Logon SOC-NODE\\Analyst",
            },
            "C:\\SOC_Investigations\\iocs_2026.csv": {
                "type": "file",
                "size": "9 KB",
                "modified": "2026-11-30 12:25",
                "attrs": "A",
                "owner": "SOC-NODE\\Analyst",
                "acl": "Analyst: Full Control | Administrators: Full Control",
                "ads": [],
                "content": "indicator,type,severity\n185.220.101.44,ipv4,CRITICAL\ncorp-0ffice365-login.net,domain,HIGH",
            },
            "C:\\SOC_Investigations\\auth_events.log": {
                "type": "file",
                "size": "128 KB",
                "modified": "2026-11-30 12:28",
                "attrs": "A",
                "owner": "NT AUTHORITY\\SYSTEM",
                "acl": "SYSTEM: Full Control | Analyst: Read",
                "ads": [],
                "content": "Nov 30 11:42:01 sshd Failed password for admin from 185.220.101.44\nNov 30 11:45:19 sshd Accepted publickey for analyst",
            },
            "C:\\SOC_Investigations\\payload.bin": {
                "type": "file",
                "size": "512 KB",
                "modified": "2026-11-30 12:30",
                "attrs": "AH",
                "owner": "SOC-NODE\\Analyst",
                "acl": "Administrators: Full Control",
                "ads": ["c2_beacon.dat ($DATA)"],
                "content": "4d5a90000300000004000000ffff0000...",
            },
            "C:\\Program Files\\SOC_EDR\\edr_agent.exe": {
                "type": "file",
                "size": "14.2 MB",
                "modified": "2026-11-29 19:12",
                "attrs": "RA",
                "owner": "NT AUTHORITY\\SYSTEM",
                "acl": "SYSTEM: Full Control | Administrators: Read & Execute",
                "ads": [],
                "content": "[SOC Endpoint Detection & Response Daemon - Active]",
            },
        }

        self._build_ui()
        self._bind_shortcuts()
        self.create_tab("C:\\SOC_Investigations")
        self.create_tab("C:\\")
        self.switch_tab(self.tabs[0])

    def _normalize_path(self, raw):
        p = raw.strip().replace("/", "\\")
        if not p:
            return "C:\\"
        if len(p) == 2 and p[1] == ":":
            return p.upper() + "\\"
        if not p.upper().startswith("C:\\"):
            p = "C:\\" + p.lstrip("\\")
        parts = p.split("\\")
        stack = ["C:"]
        for part in parts[1:]:
            if not part or part == ".":
                continue
            if part == "..":
                if len(stack) > 1:
                    stack.pop()
            else:
                stack.append(part)
        if len(stack) == 1:
            return "C:\\"
        return "\\".join(stack)

    def _join_path(self, parent_path, name):
        parent_path = self._normalize_path(parent_path)
        if parent_path == "C:\\":
            return f"C:\\{name}"
        return f"{parent_path}\\{name}"

    def _build_ui(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "NTFS.Treeview",
            background=PALETTE["bg_input"],
            foreground=PALETTE["fg_primary"],
            fieldbackground=PALETTE["bg_input"],
            borderwidth=0,
            rowheight=26,
            font=FONTS["ui"],
        )
        style.configure(
            "NTFS.Treeview.Heading",
            background=PALETTE["bg_card"],
            foreground=PALETTE["accent_cyan"],
            relief="flat",
            font=FONTS["ui_bold"],
        )
        style.map("NTFS.Treeview", background=[("selected", PALETTE["accent_blue"])])

        tab_strip = tk.Frame(self.parent, bg="#141417", padx=4, pady=4)
        tab_strip.pack(fill="x")

        self.tabs_holder = tk.Frame(tab_strip, bg="#141417")
        self.tabs_holder.pack(side="left", fill="x", expand=True)

        tk.Button(
            tab_strip,
            text="+ New Tab",
            command=lambda: self.create_tab("C:\\"),
            bg=PALETTE["bg_card"],
            fg=PALETTE["fg_primary"],
            activebackground=PALETTE["accent_blue"],
            font=("Helvetica", 9, "bold"),
            relief="flat",
            padx=8,
            pady=3,
        ).pack(side="right")

        nav = tk.Frame(self.parent, bg=PALETTE["bg_card"], padx=8, pady=6)
        nav.pack(fill="x")

        self.btn_back = tk.Button(nav, text="←", command=self.go_back, bg="#3a3a3c", fg="white", relief="flat", width=3)
        self.btn_back.pack(side="left", padx=2)

        self.btn_fwd = tk.Button(nav, text="→", command=self.go_forward, bg="#3a3a3c", fg="white", relief="flat", width=3)
        self.btn_fwd.pack(side="left", padx=2)

        self.btn_up = tk.Button(nav, text="↑", command=self.go_up, bg="#3a3a3c", fg="white", relief="flat", width=3)
        self.btn_up.pack(side="left", padx=(2, 6))

        self.addr_entry = tk.Entry(
            nav,
            font=FONTS["mono"],
            bg=PALETTE["bg_input"],
            fg=PALETTE["fg_primary"],
            insertbackground=PALETTE["accent_blue"],
            relief="flat",
            bd=5,
        )
        self.addr_entry.pack(side="left", fill="x", expand=True, padx=4)
        self.addr_entry.bind("<Return>", lambda e: self.navigate(self.addr_entry.get()))

        tk.Button(
            nav,
            text="Go",
            command=lambda: self.navigate(self.addr_entry.get()),
            bg=PALETTE["accent_blue"],
            fg="white",
            font=FONTS["ui_bold"],
            relief="flat",
            padx=10,
        ).pack(side="left", padx=(2, 8))

        tk.Label(nav, text="Search:", bg=PALETTE["bg_card"], fg=PALETTE["fg_secondary"], font=("Helvetica", 9)).pack(side="left")
        self.search_entry = tk.Entry(
            nav,
            width=18,
            font=FONTS["mono"],
            bg=PALETTE["bg_input"],
            fg=PALETTE["fg_primary"],
            insertbackground=PALETTE["accent_blue"],
            relief="flat",
            bd=5,
        )
        self.search_entry.pack(side="left", padx=4)
        self.search_entry.bind("<KeyRelease>", lambda e: self._refresh_active_view())

        act_bar = tk.Frame(self.parent, bg=PALETTE["bg_window"], pady=4)
        act_bar.pack(fill="x")

        for label, cmd, col in [
            ("+ Folder", self.new_folder_dialog, PALETTE["accent_green"]),
            ("+ File", self.new_file_dialog, PALETTE["accent_cyan"]),
            ("NTFS Security & ADS", self.show_ntfs_properties, PALETTE["accent_purple"]),
            ("Delete", self.delete_selected, PALETTE["accent_red"]),
        ]:
            tk.Button(
                act_bar,
                text=label,
                command=cmd,
                bg=PALETTE["bg_card"],
                fg=col,
                font=("Helvetica", 9, "bold"),
                relief="flat",
                padx=10,
                pady=3,
            ).pack(side="left", padx=4)

        body = tk.Frame(self.parent, bg=PALETTE["bg_window"])
        body.pack(fill="both", expand=True, pady=(4, 0))

        sidebar = tk.Frame(body, bg=PALETTE["bg_card"], width=165, padx=8, pady=8)
        sidebar.pack(side="left", fill="y", padx=(0, 8))
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="QUICK ACCESS", bg=PALETTE["bg_card"], fg=PALETTE["fg_secondary"], font=("Helvetica", 8, "bold")).pack(anchor="w", pady=(0, 6))

        shortcuts = [
            ("This PC (C:)", "C:\\"),
            ("SOC Investigations", "C:\\SOC_Investigations"),
            ("Analyst Home", "C:\\Users\\Analyst"),
            ("Desktop", "C:\\Users\\Analyst\\Desktop"),
            ("Downloads", "C:\\Users\\Analyst\\Downloads"),
            ("System32", "C:\\Windows\\System32"),
            ("Program Files", "C:\\Program Files"),
        ]
        for label, target in shortcuts:
            tk.Button(
                sidebar,
                text=label,
                command=lambda p=target: self.navigate(p),
                bg=PALETTE["bg_card"],
                fg=PALETTE["fg_primary"],
                activebackground=PALETTE["accent_blue"],
                anchor="w",
                font=("Helvetica", 9),
                relief="flat",
                padx=6,
                pady=4,
            ).pack(fill="x", pady=1)

        tk.Label(sidebar, text="\nNTFS VOLUME", bg=PALETTE["bg_card"], fg=PALETTE["fg_secondary"], font=("Helvetica", 8, "bold")).pack(anchor="w", pady=(8, 4))
        used_gb = self.volume_info["total_gb"] - self.volume_info["free_gb"]
        tk.Label(
            sidebar,
            text=f"OS_NTFS (C:)\nFS: NTFS (4KB)\n{used_gb:.1f} / {self.volume_info['total_gb']:.0f} GB",
            bg=PALETTE["bg_card"],
            fg=PALETTE["accent_green"],
            font=("Courier", 8),
            justify="left",
        ).pack(anchor="w")

        right_pane = tk.Frame(body, bg=PALETTE["bg_window"])
        right_pane.pack(side="left", fill="both", expand=True)

        self.tab_viewport = tk.Frame(right_pane, bg=PALETTE["bg_input"])
        self.tab_viewport.pack(fill="both", expand=True)

        self.detail_box = tk.Text(
            right_pane,
            height=5,
            font=FONTS["mono"],
            bg=PALETTE["bg_card"],
            fg=PALETTE["fg_primary"],
            relief="flat",
            padx=10,
            pady=6,
            wrap="word",
        )
        self.detail_box.pack(fill="x", pady=(6, 0))
        self.detail_box.insert("1.0", "Select an item to view NTFS owner, ACL permissions, Alternate Data Streams (ADS), or file content.")
        self.detail_box.config(state="disabled")

        self.status_bar = tk.Label(
            self.parent,
            text="Ready | File System: NTFS",
            bg=PALETTE["bg_card"],
            fg=PALETTE["fg_secondary"],
            font=("Courier", 9),
            anchor="w",
            padx=8,
            pady=3,
        )
        self.status_bar.pack(fill="x", pady=(4, 0))

    def _bind_shortcuts(self):
        self.top_win.bind("<Control-t>", lambda e: self.create_tab("C:\\") or "break")
        self.top_win.bind("<Control-w>", lambda e: self.close_tab(self.active_tab) or "break")
        self.top_win.bind("<Alt-Left>", lambda e: self.go_back() or "break")
        self.top_win.bind("<Alt-Right>", lambda e: self.go_forward() or "break")

    def create_tab(self, path="C:\\"):
        norm = self._normalize_path(path)
        if norm not in self.ntfs_tree or self.ntfs_tree[norm]["type"] != "dir":
            norm = "C:\\"

        self._tab_seq += 1
        tab = ExplorerTab(self._tab_seq, norm)

        pill = tk.Frame(self.tabs_holder, bg="#252529", padx=3, pady=2)
        pill.pack(side="left", padx=(0, 4))

        btn = tk.Button(
            pill,
            text=self._tab_label(norm),
            command=lambda t=tab: self.switch_tab(t),
            bg="#252529",
            fg=PALETTE["fg_secondary"],
            font=("Helvetica", 9, "bold"),
            relief="flat",
            padx=6,
            pady=2,
        )
        btn.pack(side="left")

        close_b = tk.Button(
            pill,
            text="×",
            command=lambda t=tab: self.close_tab(t),
            bg="#252529",
            fg=PALETTE["fg_secondary"],
            activebackground=PALETTE["accent_red"],
            font=("Helvetica", 9, "bold"),
            relief="flat",
            padx=4,
        )
        close_b.pack(side="left")

        frame = tk.Frame(self.tab_viewport, bg=PALETTE["bg_input"])
        cols = ("name", "type", "size", "attrs", "owner", "modified")
        tree = ttk.Treeview(frame, columns=cols, show="headings", style="NTFS.Treeview")
        tree.heading("name", text="Name", anchor="w")
        tree.heading("type", text="Type", anchor="w")
        tree.heading("size", text="Size", anchor="e")
        tree.heading("attrs", text="NTFS Attrs", anchor="center")
        tree.heading("owner", text="NTFS Owner", anchor="w")
        tree.heading("modified", text="Date Modified", anchor="w")

        tree.column("name", width=190, anchor="w")
        tree.column("type", width=85, anchor="w")
        tree.column("size", width=75, anchor="e")
        tree.column("attrs", width=85, anchor="center")
        tree.column("owner", width=155, anchor="w")
        tree.column("modified", width=125, anchor="w")

        scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True)

        tree.bind("<Double-1>", lambda e, t=tab: self._on_double_click(t))
        tree.bind("<<TreeviewSelect>>", lambda e, t=tab: self._on_select(t))

        tab.pill = pill
        tab.tab_btn = btn
        tab.close_btn = close_b
        tab.frame = frame
        tab.tree = tree

        self.tabs.append(tab)
        self.switch_tab(tab)
        return tab

    def _tab_label(self, path):
        if path == "C:\\":
            return "C:\\"
        last = path.split("\\")[-1]
        return (last[:14] + "…") if len(last) > 15 else last

    def switch_tab(self, tab):
        if tab not in self.tabs:
            return
        self.active_tab = tab
        for t in self.tabs:
            if t.frame:
                t.frame.pack_forget()
            active = t is tab
            bg = PALETTE["bg_card"] if active else "#252529"
            fg = PALETTE["fg_primary"] if active else PALETTE["fg_secondary"]
            t.pill.config(bg=bg)
            t.tab_btn.config(bg=bg, fg=fg, text=self._tab_label(t.path))
            t.close_btn.config(bg=bg, fg=fg)

        tab.frame.pack(fill="both", expand=True)
        self.addr_entry.delete(0, tk.END)
        self.addr_entry.insert(0, tab.path)
        self._refresh_tab(tab)

    def close_tab(self, tab):
        if tab is None or tab not in self.tabs:
            return
        if len(self.tabs) == 1:
            tab.path = "C:\\"
            tab.history = ["C:\\"]
            tab.history_idx = 0
            self.switch_tab(tab)
            return

        idx = self.tabs.index(tab)
        was_active = self.active_tab is tab
        tab.pill.destroy()
        tab.frame.destroy()
        self.tabs.remove(tab)
        if was_active:
            self.switch_tab(self.tabs[min(idx, len(self.tabs) - 1)])

    def navigate(self, raw_path):
        tab = self.active_tab or self.create_tab("C:\\")
        target = self._normalize_path(raw_path)
        node = self.ntfs_tree.get(target)
        if not node:
            messagebox.showwarning("NTFS Path Not Found", f"The path '{target}' does not exist on C:\\.")
            return
        if node["type"] == "file":
            self._show_node_details(target)
            return
        tab.record(target)
        self.addr_entry.delete(0, tk.END)
        self.addr_entry.insert(0, target)
        tab.tab_btn.config(text=self._tab_label(target))
        self._refresh_tab(tab)

    def go_back(self):
        if self.active_tab and self.active_tab.back():
            self.addr_entry.delete(0, tk.END)
            self.addr_entry.insert(0, self.active_tab.path)
            self.active_tab.tab_btn.config(text=self._tab_label(self.active_tab.path))
            self._refresh_tab(self.active_tab)

    def go_forward(self):
        if self.active_tab and self.active_tab.forward():
            self.addr_entry.delete(0, tk.END)
            self.addr_entry.insert(0, self.active_tab.path)
            self.active_tab.tab_btn.config(text=self._tab_label(self.active_tab.path))
            self._refresh_tab(self.active_tab)

    def go_up(self):
        if not self.active_tab or self.active_tab.path == "C:\\":
            return
        parent_p = "\\".join(self.active_tab.path.split("\\")[:-1]) or "C:\\"
        if parent_p == "C:":
            parent_p = "C:\\"
        self.navigate(parent_p)

    def _refresh_active_view(self):
        if self.active_tab:
            self._refresh_tab(self.active_tab)

    def _refresh_tab(self, tab):
        tree = tab.tree
        for row in tree.get_children():
            tree.delete(row)

        dir_node = self.ntfs_tree.get(tab.path)
        if not dir_node or dir_node["type"] != "dir":
            return

        query = self.search_entry.get().strip().lower()
        items = []
        for child_name in dir_node.get("children", []):
            if query and query not in child_name.lower():
                continue
            full_p = self._join_path(tab.path, child_name)
            meta = self.ntfs_tree.get(full_p)
            if not meta:
                continue
            is_dir = meta["type"] == "dir"
            items.append((
                0 if is_dir else 1,
                child_name.lower(),
                child_name,
                "File folder" if is_dir else "NTFS File",
                "" if is_dir else meta.get("size", "0 KB"),
                meta.get("attrs", "A"),
                meta.get("owner", "SYSTEM"),
                meta.get("modified", ""),
            ))

        items.sort(key=lambda r: (r[0], r[1]))
        for _, _, name, ftype, size, attrs, owner, mod in items:
            prefix = "📁 " if ftype == "File folder" else "📄 "
            tree.insert("", tk.END, iid=name, values=(prefix + name, ftype, size, attrs, owner, mod))

        self.btn_back.config(state="normal" if tab.can_back() else "disabled")
        self.btn_fwd.config(state="normal" if tab.can_forward() else "disabled")
        self.status_bar.config(text=f"{tab.path}  |  {len(items)} object(s)  |  NTFS (4096-byte clusters)")

    def _selected_child_path(self, tab):
        sel = tab.tree.selection()
        if not sel:
            return None
        return self._join_path(tab.path, sel[0])

    def _on_double_click(self, tab):
        full_p = self._selected_child_path(tab)
        if not full_p or full_p not in self.ntfs_tree:
            return
        if self.ntfs_tree[full_p]["type"] == "dir":
            self.navigate(full_p)
        else:
            self._show_node_details(full_p)

    def _on_select(self, tab):
        full_p = self._selected_child_path(tab)
        if full_p and full_p in self.ntfs_tree:
            self._show_node_details(full_p)

    def _show_node_details(self, full_p):
        meta = self.ntfs_tree.get(full_p, {})
        ads_list = meta.get("ads", [])
        ads_str = ", ".join(ads_list) if ads_list else "None ($DATA only)"
        extra = ""
        if meta.get("type") == "file":
            extra = f"\nPreview: {meta.get('content', '')[:160]}"

        info = (
            f"Path: {full_p}  |  Attrs: {meta.get('attrs', 'A')}  |  Owner: {meta.get('owner', 'SYSTEM')}\n"
            f"NTFS ACL: {meta.get('acl', 'Standard')}\n"
            f"Alternate Data Streams (ADS): {ads_str}{extra}"
        )
        self.detail_box.config(state="normal")
        self.detail_box.delete("1.0", tk.END)
        self.detail_box.insert("1.0", info)
        self.detail_box.config(state="disabled")

    def show_ntfs_properties(self):
        if not self.active_tab:
            return
        target = self._selected_child_path(self.active_tab) or self.active_tab.path
        meta = self.ntfs_tree.get(target)
        if not meta:
            return
        ads = "\n  - ".join(meta.get("ads", [])) or "None"
        messagebox.showinfo(
            "NTFS Properties & Security",
            f"Object: {target}\n"
            f"Type: {meta['type'].upper()}\n"
            f"NTFS Attributes: {meta.get('attrs', 'A')} (R=ReadOnly, H=Hidden, S=System, A=Archive)\n"
            f"Owner: {meta.get('owner')}\n"
            f"DACL: {meta.get('acl')}\n\n"
            f"Alternate Data Streams:\n  - {ads}",
        )

    def new_folder_dialog(self):
        if not self.active_tab:
            return
        win = tk.Toplevel(self.parent)
        win.title("New NTFS Folder")
        win.geometry("320x130")
        win.configure(bg=PALETTE["bg_window"])
        tk.Label(win, text="Folder Name:", bg=PALETTE["bg_window"], fg="white", font=FONTS["ui_bold"]).pack(pady=(12, 4))
        ent = tk.Entry(win, bg=PALETTE["bg_input"], fg="white", font=FONTS["mono"])
        ent.pack(padx=16, fill="x")
        ent.focus_set()

        def create():
            name = ent.get().strip()
            if not name:
                return
            parent_p = self.active_tab.path
            full_p = self._join_path(parent_p, name)
            if full_p in self.ntfs_tree:
                messagebox.showerror("Error", "Item already exists.")
                return
            self.ntfs_tree[parent_p]["children"].append(name)
            self.ntfs_tree[full_p] = {
                "type": "dir",
                "modified": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "attrs": "D",
                "owner": "SOC-NODE\\Analyst",
                "acl": "Analyst: Full Control | SYSTEM: Full Control",
                "children": [],
            }
            win.destroy()
            self._refresh_active_view()

        tk.Button(win, text="Create", command=create, bg=PALETTE["accent_blue"], fg="white", relief="flat", padx=14, pady=4).pack(pady=10)

    def new_file_dialog(self):
        if not self.active_tab:
            return
        win = tk.Toplevel(self.parent)
        win.title("New NTFS File")
        win.geometry("320x130")
        win.configure(bg=PALETTE["bg_window"])
        tk.Label(win, text="File Name (e.g. notes.txt):", bg=PALETTE["bg_window"], fg="white", font=FONTS["ui_bold"]).pack(pady=(12, 4))
        ent = tk.Entry(win, bg=PALETTE["bg_input"], fg="white", font=FONTS["mono"])
        ent.pack(padx=16, fill="x")
        ent.focus_set()

        def create():
            name = ent.get().strip()
            if not name:
                return
            parent_p = self.active_tab.path
            full_p = self._join_path(parent_p, name)
            if full_p in self.ntfs_tree:
                messagebox.showerror("Error", "Item already exists.")
                return
            self.ntfs_tree[parent_p]["children"].append(name)
            self.ntfs_tree[full_p] = {
                "type": "file",
                "size": "1 KB",
                "modified": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "attrs": "A",
                "owner": "SOC-NODE\\Analyst",
                "acl": "Analyst: Full Control | SYSTEM: Full Control",
                "ads": [],
                "content": "Created in NTFS File Explorer.",
            }
            win.destroy()
            self._refresh_active_view()

        tk.Button(win, text="Create", command=create, bg=PALETTE["accent_green"], fg="black", relief="flat", padx=14, pady=4).pack(pady=10)

    def delete_selected(self):
        if not self.active_tab:
            return
        sel = self.active_tab.tree.selection()
        if not sel:
            return
        name = sel[0]
        full_p = self._join_path(self.active_tab.path, name)
        if messagebox.askyesno("Confirm Delete", f"Delete '{full_p}' from NTFS volume?"):
            children = self.ntfs_tree[self.active_tab.path]["children"]
            if name in children:
                children.remove(name)
            self.ntfs_tree.pop(full_p, None)
            self._refresh_active_view()
