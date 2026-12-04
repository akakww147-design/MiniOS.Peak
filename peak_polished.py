#!/usr/bin/env python3
"""Polished MiniOS Peak launcher with a refined Doc and simulated admin terminal.

This add-on keeps the original Peak apps and virtual filesystem. Admin commands
are simulated in the preview only; they never elevate privileges on the host.
"""
from __future__ import annotations

import platform
import re
import shlex
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

from minios_peak import APP_NAME, Peak


class PolishedPeak(Peak):
    def __init__(self, root: tk.Tk):
        self.admin_mode = False
        self.virtual_users = ["guest"]
        self.virtual_permissions = {}
        self.command_history = []
        super().__init__(root)
        self.root.title(APP_NAME + " — Polished Preview")
        self._polish_doc()

    def _polish_doc(self):
        """Build a polished bottom Doc with native, guaranteed-visible labels."""
        style = ttk.Style(self.root)
        style.configure("PeakDoc.TFrame", background="#12252d", borderwidth=0, padding=(10, 8))
        style.configure("PeakDoc.TLabel", background="#12252d", foreground="#d7e5df",
                        font=("Segoe UI", 9, "bold"))

        for child in self.dock.winfo_children():
            child.destroy()

        self.dock.configure(style="PeakDoc.TFrame")

        def doc_button(parent, label, command):
            return tk.Button(parent, text=label, command=command,
                             bg="#1d3940", fg="#ffffff",
                             activebackground="#31564f", activeforeground="#ffffff",
                             font=("Segoe UI", 10, "bold"), relief="flat",
                             borderwidth=0, padx=11, pady=7, cursor="hand2")

        tk.Label(self.dock, text="Doc", bg="#12252d", fg="#d7e5df",
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=(2, 8))
        tk.Frame(self.dock, width=1, bg="#4d6968").pack(side="left", fill="y", padx=5)

        doc_button(self.dock, "⊞  Start", self.toggle_menu).pack(side="left", padx=(0, 5))
        tk.Frame(self.dock, width=1, bg="#4d6968").pack(side="left", fill="y", padx=5)

        for label, callback in (("▤  Files", self.open_files), ("✎  Notes", self.open_notes),
                                ("⌘  Terminal", self.open_terminal), ("◎  Browser", self.open_browser)):
            doc_button(self.dock, label, callback).pack(side="left", padx=3)

        tk.Frame(self.dock, width=1, bg="#4d6968").pack(side="left", fill="y", padx=5)
        tk.Label(self.dock, text="PEAK", bg="#12252d", fg="#d7e5df",
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=(4, 6))
        self.clock = tk.Label(self.dock, text="", bg="#12252d", fg="#d7e5df",
                              font=("Segoe UI", 9, "bold"), padx=8, pady=5)
        self.clock.pack(side="left")
        self.dock.lift()

    def open_terminal(self):
        win = self.window("terminal", "Peak Terminal — Virtual Admin Console", "790x540")
        if getattr(win, "polished_terminal_ready", False):
            return
        win.polished_terminal_ready = True
        outer = ttk.Frame(win, padding=10)
        outer.pack(fill="both", expand=True)
        header = ttk.Frame(outer)
        header.pack(fill="x", pady=(0, 7))
        ttk.Label(header, text="PEAK TERMINAL", font=("Segoe UI", 12, "bold")).pack(side="left")
        self.admin_badge = ttk.Label(header, text=" GUEST MODE ", foreground="#45745f")
        self.admin_badge.pack(side="right")
        output = tk.Text(outer, bg="#0c151a", fg="#d8e6e1", insertbackground="white",
                         font=("Cascadia Mono", 10), wrap="word", state="disabled",
                         relief="flat", padx=10, pady=9)
        output.pack(fill="both", expand=True)
        row = ttk.Frame(outer)
        row.pack(fill="x", pady=(8, 0))
        prompt = ttk.Label(row, text=f"guest@peak:{self.cwd}$", font=("Consolas", 10, "bold"))
        prompt.pack(side="left", padx=(0, 7))
        entry = ttk.Entry(row, font=("Consolas", 10))
        entry.pack(side="left", fill="x", expand=True)
        ttk.Button(row, text="Run", command=lambda: execute()).pack(side="left", padx=(7, 0))

        def write(text=""):
            output.configure(state="normal")
            output.insert("end", str(text) + "\n")
            output.see("end")
            output.configure(state="disabled")

        def update_prompt():
            username = "admin" if self.admin_mode else "guest"
            prompt.configure(text=f"{username}@peak:{self.cwd}$")
            self.admin_badge.configure(
                text=" ADMIN · SIMULATED " if self.admin_mode else " GUEST MODE ",
                foreground="#a05a43" if self.admin_mode else "#45745f")

        def execute(_event=None):
            line = entry.get().strip()
            entry.delete(0, "end")
            if not line:
                return "break"
            self.command_history.append(line)
            write(f"{prompt.cget('text')} {line}")
            try:
                parts = shlex.split(line)
            except ValueError as exc:
                write(f"parse error: {exc}")
                return "break"
            command, args = parts[0].lower(), parts[1:]
            if command in ("help", "?"):
                write("BASIC: help, clear, echo, date, time, uptime, version, whoami, id")
                write("FILES: pwd, ls, cd, mkdir, touch, cat, write, rm")
                write("ADMIN SIM: sudo, users, user add <name>, chmod <mode> <virtual-path>, sysinfo")
                write("OTHER: apps, browser, history, sleep, restart, shutdown")
                write("This is a virtual shell; it never runs host commands or changes Windows.")
            elif command in ("clear", "cls"):
                output.configure(state="normal")
                output.delete("1.0", "end")
                output.configure(state="disabled")
            elif command == "echo":
                write(" ".join(args))
            elif command == "date":
                write(datetime.now().strftime("%A, %B %d, %Y"))
            elif command == "time":
                write(datetime.now().strftime("%H:%M:%S"))
            elif command == "uptime":
                write(str(datetime.now() - self.started_at).split(".")[0])
            elif command in ("version", "ver"):
                write(APP_NAME + " — simulated preview")
            elif command == "whoami":
                write("admin (simulated)" if self.admin_mode else "guest")
            elif command == "id":
                write("uid=0(admin-simulated)" if self.admin_mode else "uid=1000(guest)")
            elif command == "sysinfo":
                write(f"MiniOS Peak preview | Host platform: {platform.system()} | Python {platform.python_version()}")
                write("Host details are informational only; this terminal cannot administer the host OS.")
            elif command in ("sudo", "admin"):
                if self.admin_mode:
                    self.admin_mode = False
                    write("Left simulated admin mode.")
                elif messagebox.askyesno("Simulated administrator mode",
                        "Enable admin features inside the MiniOS Peak virtual terminal?\n\n"
                        "This grants no permissions on Windows and does not run system commands.", parent=win):
                    self.admin_mode = True
                    write("Simulated admin mode enabled for this terminal session.")
                else:
                    write("Admin mode was not enabled.")
                update_prompt()
            elif command == "users":
                write("Virtual users: " + ", ".join(self.virtual_users))
            elif command == "user":
                self._terminal_user(args, write)
            elif command == "chmod":
                self._terminal_chmod(args, write)
            elif command == "history":
                for index, previous in enumerate(self.command_history[-30:], 1):
                    write(f"{index:>2}  {previous}")
            elif command == "pwd":
                write(self.cwd)
            elif command in ("ls", "dir"):
                write("  ".join(self.list_virtual()) or "(empty)")
            elif command == "cd":
                target = self.resolve_path(args[0] if args else "/home/guest")
                if target in self.directories:
                    self.cwd = target
                else:
                    write(f"cd: virtual folder not found: {target}")
            elif command == "mkdir":
                self.virtual_mkdir(args, write)
            elif command == "touch":
                self.virtual_touch(args, write)
            elif command == "cat":
                self.virtual_cat(args, write)
            elif command == "write":
                self.virtual_write(args, write)
            elif command in ("rm", "del"):
                self.virtual_rm(args, write)
            elif command == "apps":
                write("Files  Notes  Calculator  Terminal  Settings  Kernel Browser  Snake  Fluffy Bird")
            elif command == "browser":
                self.open_browser()
            elif command == "sleep":
                write("Minimizing the preview (simulated sleep).")
                win.after(200, win.iconify)
            elif command == "restart":
                write("Use Start → Restart preview to reset the virtual session.")
            elif command == "shutdown":
                write("No computer shutdown performed. Use Start → Shut down preview to close this app.")
            else:
                write(f"{command}: not a MiniOS Peak virtual command. Type help.")
            update_prompt()
            entry.focus_set()
            return "break"

        entry.bind("<Return>", execute)
        write("MiniOS Peak Terminal — virtual shell with simulated admin tools.")
        write('Type "help" to list commands. Use "sudo" to toggle simulated admin mode.')
        entry.focus_set()

    def _terminal_user(self, args, write):
        if args == ["list"]:
            write("Virtual users: " + ", ".join(self.virtual_users))
        elif len(args) == 2 and args[0] == "add":
            if not self.admin_mode:
                write("permission denied: run sudo to enable simulated admin mode")
                return
            name = args[1]
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,23}", name):
                write("user add: use 1–24 letters, numbers, _ or -; start with a letter")
            elif name in self.virtual_users:
                write("user already exists")
            else:
                self.virtual_users.append(name)
                write(f"created virtual user {name}")
        else:
            write("usage: user list | user add <name>")

    def _terminal_chmod(self, args, write):
        if len(args) != 2:
            write("usage: chmod <mode> <virtual-path>  (example: chmod 644 welcome.txt)")
            return
        if not self.admin_mode:
            write("permission denied: run sudo to enable simulated admin mode")
            return
        mode, value = args
        if not re.fullmatch(r"[0-7]{3,4}", mode):
            write("chmod: mode must be three or four octal digits")
            return
        path = self.resolve_path(value)
        if path not in self.files and path not in self.directories:
            write("chmod: virtual path not found")
            return
        self.virtual_permissions[path] = mode
        write(f"virtual permissions for {path} set to {mode}; host permissions unchanged")


def main():
    root = tk.Tk()
    PolishedPeak(root)
    root.mainloop()


if __name__ == "__main__":
    main()
