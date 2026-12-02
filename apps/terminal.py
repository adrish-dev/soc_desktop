import tkinter as tk
import socket
import subprocess
import platform
from theme import PALETTE, FONTS


class SOCTerminalApp:
    """Interactive SOC Analyst Terminal with virtual files and network diagnostics."""

    def __init__(self, parent):
        self.parent = parent
        self.history = []
        self.hist_idx = 0
        self.prompt = "analyst@soc-node:~$ "

        self.virtual_files = {
            "auth.log": (
                "Nov 30 11:40:12 soc-node sshd[4412]: Failed password for root from 185.220.101.44 port 51204 ssh2\n"
                "Nov 30 11:40:15 soc-node sshd[4412]: Failed password for admin from 185.220.101.44 port 51208 ssh2\n"
                "Nov 30 11:40:19 soc-node sshd[4412]: Failed password for analyst from 185.220.101.44 port 51211 ssh2\n"
                "Nov 30 11:45:02 soc-node sshd[4489]: Accepted publickey for analyst from 10.10.2.15 port 60122 ssh2"
            ),
            "ioc_list.txt": (
                "# Active Indicators of Compromise (2026)\n"
                "IPv4: 185.220.101.44   | Severity: CRITICAL | Tag: BruteForce-C2\n"
                "Domain: corp-0ffice365-login.net | Severity: HIGH | Tag: Phishing\n"
                "SHA256: 9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08"
            ),
            "notes.md": (
                "# Shift Handover Notes\n"
                "- Intercepted Caesar Cipher (Shift 3): WKH DWWDFN VWDUWV DW PLGQLJKW\n"
                "- Decode using Cipher Lab before closing the incident ticket."
            ),
        }

        self._build_ui()

    def _build_ui(self):
        self.output = tk.Text(
            self.parent,
            bg="#0b0d12",
            fg=PALETTE["accent_green"],
            insertbackground=PALETTE["accent_green"],
            font=FONTS["mono"],
            relief="flat",
            padx=10,
            pady=10,
            wrap="word",
        )
        self.output.pack(fill="both", expand=True)
        self.output.bind("<Return>", self._on_enter)
        self.output.bind("<Up>", self._on_up)
        self.output.bind("<Down>", self._on_down)
        self.output.bind("<Key>", self._protect_prompt)

        banner = (
            "SOC Desktop OS Terminal [zsh 5.9 — Forensic Shell]\n"
            "Type 'help' for available security & network commands.\n\n"
        )
        self.output.insert(tk.END, banner)
        self._insert_prompt()
        self.output.focus_set()

    def _insert_prompt(self):
        self.output.insert(tk.END, self.prompt)
        self.output.mark_set("prompt_end", tk.END + "-1c")
        self.output.mark_gravity("prompt_end", tk.LEFT)
        self.output.see(tk.END)

    def _protect_prompt(self, event):
        if event.keysym in ("Up", "Down", "Left", "Right"):
            return
        if self.output.compare(tk.INSERT, "<", "prompt_end"):
            self.output.mark_set(tk.INSERT, tk.END)
        if event.keysym == "BackSpace" and self.output.compare(tk.INSERT, "<=", "prompt_end"):
            return "break"

    def _on_up(self, event):
        if not self.history:
            return "break"
        self.hist_idx = max(0, self.hist_idx - 1)
        self._replace_current_cmd(self.history[self.hist_idx])
        return "break"

    def _on_down(self, event):
        if not self.history:
            return "break"
        self.hist_idx = min(len(self.history), self.hist_idx + 1)
        cmd = self.history[self.hist_idx] if self.hist_idx < len(self.history) else ""
        self._replace_current_cmd(cmd)
        return "break"

    def _replace_current_cmd(self, text):
        self.output.delete("prompt_end", tk.END)
        self.output.insert("prompt_end", text)
        self.output.see(tk.END)

    def _on_enter(self, event):
        cmd_line = self.output.get("prompt_end", tk.END).strip()
        self.output.insert(tk.END, "\n")
        if cmd_line:
            self.history.append(cmd_line)
            self.hist_idx = len(self.history)
            self._execute(cmd_line)
        self._insert_prompt()
        return "break"

    def _write(self, text):
        self.output.insert(tk.END, text + "\n")

    def _execute(self, cmd_line):
        parts = cmd_line.split()
        cmd = parts[0].lower()
        args = parts[1:]

        if cmd == "help":
            self._write(
                "Available commands:\n"
                "  help              Show this help message\n"
                "  ls                List SOC workspace files\n"
                "  cat <file>        Read file contents (auth.log, ioc_list.txt, notes.md)\n"
                "  whoami            Display active analyst session\n"
                "  netstat           Show active network sockets\n"
                "  nslookup <host>   Resolve DNS address\n"
                "  ping <host>       Send ICMP echo test\n"
                "  scan <ip>         Simulated port & risk scan\n"
                "  clear             Clear terminal output"
            )
        elif cmd == "ls":
            self._write("  ".join(self.virtual_files.keys()))
        elif cmd == "cat":
            if not args:
                self._write("Usage: cat <filename>")
            elif args[0] in self.virtual_files:
                self._write(self.virtual_files[args[0]])
            else:
                self._write(f"cat: {args[0]}: No such file or directory")
        elif cmd == "whoami":
            self._write("soc-node\\analyst (Role: Tier-2 Incident Responder)")
        elif cmd == "netstat":
            self._write(
                "Proto  Local Address          Foreign Address        State\n"
                "TCP    10.10.2.15:22          10.10.2.1:54310        ESTABLISHED\n"
                "TCP    10.10.2.15:443         185.220.101.44:49812   SYN_RECV [FLAGGED]\n"
                "TCP    10.10.2.15:8443        0.0.0.0:*              LISTENING"
            )
        elif cmd == "nslookup":
            if not args:
                self._write("Usage: nslookup <domain>")
                return
            try:
                ip = socket.gethostbyname(args[0])
                self._write(f"Server: 1.1.1.1\nName:   {args[0]}\nAddress: {ip}")
            except Exception as exc:
                self._write(f"nslookup failed: {exc}")
        elif cmd == "ping":
            if not args:
                self._write("Usage: ping <host>")
                return
            flag = "-n" if platform.system().lower() == "windows" else "-c"
            try:
                res = subprocess.run(["ping", flag, "2", args[0]], capture_output=True, text=True, timeout=5)
                self._write(res.stdout.strip() or res.stderr.strip())
            except Exception as exc:
                self._write(f"ping error: {exc}")
        elif cmd == "scan":
            target = args[0] if args else "185.220.101.44"
            self._write(
                f"Scanning {target}...\n"
                "  22/tcp   OPEN     OpenSSH 8.9\n"
                "  443/tcp  OPEN     TLS C2 Listener [SUSPICIOUS]\n"
                "  445/tcp  FILTERED SMB\n"
                "Threat Score: 92/100 (HIGH RISK)"
            )
        elif cmd == "clear":
            self.output.delete("1.0", tk.END)
        else:
            self._write(f"zsh: command not found: {cmd}")
