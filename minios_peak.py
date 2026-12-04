#!/usr/bin/env python3
"""MiniOS Peak — a desktop simulation built with Python and Tkinter.

This is an application preview, not an operating system. Its terminal and files
are virtual and isolated from the host computer. Web pages open in the default
browser unless the optional Qt WebEngine browser is installed.
"""
from __future__ import annotations

import ast
import operator
import random
import tkinter as tk
import webbrowser
from datetime import datetime
from tkinter import messagebox, simpledialog, ttk

APP_NAME = "MiniOS Peak"
THEMES = {
    "Peak Aurora": {"top": "#132a45", "bottom": "#537f86", "water": "#142f3a", "tree": "#153d3a", "panel": "#142733", "accent": "#8dd3c7"},
    "Everglades": {"top": "#172b43", "bottom": "#e59668", "water": "#17383b", "tree": "#183638", "panel": "#182d34", "accent": "#e8c28f"},
    "Blue Hour": {"top": "#10253d", "bottom": "#6e91a1", "water": "#12343f", "tree": "#183b3e", "panel": "#152b3c", "accent": "#9ac9eb"},
    "Marsh Morning": {"top": "#415b58", "bottom": "#c6b28a", "water": "#34534c", "tree": "#23483b", "panel": "#243b35", "accent": "#d8d1a7"},
}


class Peak:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title(APP_NAME)
        root.geometry("1180x760")
        root.minsize(820, 560)
        self.started_at = datetime.now()
        self.theme_name = "Peak Aurora"
        self.theme = THEMES[self.theme_name]
        self.windows: dict[str, tk.Toplevel] = {}
        self.menu_open = False
        self.cwd = "/home/guest"
        self.directories = {"/", "/home", "/home/guest", "/documents", "/games"}
        self.files = {
            "/home/guest/welcome.txt": "Welcome to MiniOS Peak!\nExplore the desktop, games, and virtual terminal.\n",
            "/documents/readme.txt": "Your Peak files are simulated in memory and reset when the app closes.\n",
        }
        self._build_ui()
        self.draw_wallpaper()
        self.update_clock()

    def _build_ui(self):
        self.canvas = tk.Canvas(self.root, highlightthickness=0, bd=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.root.tk.call("lower", self.canvas._w)
        self.canvas.bind("<Configure>", self.draw_wallpaper)

        self.shortcuts = tk.Frame(self.root, bg="#17383b")
        self.shortcuts.place(x=22, y=72)
        for name, icon, callback in self.apps():
            tk.Button(self.shortcuts, text=f"{icon}  {name}", command=callback,
                      bg="#17383b", fg="#f5f4ed", activebackground="#31504d",
                      activeforeground="white", relief="flat", anchor="w", width=19,
                      padx=10, pady=8, font=("Segoe UI", 10, "bold"), cursor="hand2").pack(pady=2)

        self.dock = ttk.Frame(self.root, padding=(9, 6))
        self.dock.place(relx=.5, rely=1, anchor="s", y=-12)
        ttk.Button(self.dock, text="⊞ Start", command=self.toggle_menu).pack(side="left", padx=3)
        for title, callback in (("Files", self.open_files), ("Notes", self.open_notes),
                                ("Terminal", self.open_terminal), ("Browser", self.open_browser)):
            ttk.Button(self.dock, text=title, command=callback).pack(side="left", padx=2)
        self.clock = ttk.Label(self.dock, text="", font=("Segoe UI", 10, "bold"), padding=(10, 5))
        self.clock.pack(side="left")

        self.menu = tk.Frame(self.root, bg=self.theme["panel"], padx=14, pady=12,
                             highlightthickness=1, highlightbackground="#8dd3c7")
        tk.Label(self.menu, text="MINIOS PEAK", bg=self.theme["panel"], fg="#f8f2df",
                 font=("Segoe UI", 15, "bold")).pack(anchor="w")
        self.menu_time = tk.Label(self.menu, text="", bg=self.theme["panel"], fg="#bbd0ca",
                                  font=("Segoe UI", 10))
        self.menu_time.pack(anchor="w", pady=(2, 10))
        tk.Label(self.menu, text="YOUR APPS", bg=self.theme["panel"], fg=self.theme["accent"],
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 4))
        self.menu_apps = tk.Frame(self.menu, bg=self.theme["panel"])
        self.menu_apps.pack(fill="x")
        ttk.Separator(self.menu).pack(fill="x", pady=9)
        power = tk.Frame(self.menu, bg=self.theme["panel"])
        power.pack(fill="x")
        for label, callback in (("Sleep preview", self.sleep_preview),
                                ("Restart preview", self.restart_preview),
                                ("Shut down preview", self.close_preview)):
            ttk.Button(power, text=label, command=lambda cb=callback: self.menu_action(cb)).pack(fill="x", pady=2)
        self.populate_menu_apps()
        self.menu.place_forget()
        self.root.bind("<Escape>", lambda _e: self.close_menu())

    def apps(self):
        return [("Files", "▤", self.open_files), ("Notes", "✎", self.open_notes),
                ("Calculator", "＋", self.open_calculator), ("Terminal", "⌘", self.open_terminal),
                ("Settings", "⚙", self.open_settings), ("Kernel Browser", "◎", self.open_browser),
                ("Snake", "◆", self.open_snake), ("Fluffy Bird", "◉", self.open_bird)]

    def populate_menu_apps(self):
        for child in self.menu_apps.winfo_children(): child.destroy()
        for i, (name, _icon, callback) in enumerate(self.apps()):
            ttk.Button(self.menu_apps, text=name, command=lambda cb=callback: self.menu_action(cb)).grid(
                row=i//2, column=i%2, sticky="ew", padx=2, pady=2)
        self.menu_apps.columnconfigure(0, weight=1)
        self.menu_apps.columnconfigure(1, weight=1)

    @staticmethod
    def blend(a, b, t):
        rgb_a = [int(a[i:i+2], 16) for i in (1, 3, 5)]
        rgb_b = [int(b[i:i+2], 16) for i in (1, 3, 5)]
        return "#"+"".join(f"{round(x+(y-x)*t):02x}" for x, y in zip(rgb_a, rgb_b))

    def draw_wallpaper(self, _event=None):
        if not hasattr(self, "canvas"): return
        c = self.canvas
        w, h = max(1, c.winfo_width()), max(1, c.winfo_height())
        c.delete("wall")
        horizon = int(h*.62)
        for y in range(0, horizon, 2):
            color = self.blend(self.theme["top"], self.theme["bottom"], y/max(horizon, 1))
            c.create_rectangle(0, y, w, y+2, fill=color, outline="", tags="wall")
        sx, sy = int(w*.77), int(h*.39)
        for r, color in ((85, "#d9b17f"), (62, "#edc994"), (38, "#ffe1aa")):
            c.create_oval(sx-r, sy-r, sx+r, sy+r, fill=color, outline="", tags="wall")
        c.create_rectangle(0, horizon, w, h, fill=self.theme["water"], outline="", tags="wall")
        c.create_polygon(0, horizon+12, w*.12, horizon-7, w*.27, horizon+13,
                         w*.42, horizon-10, w*.58, horizon+10, w*.78, horizon-8,
                         w, horizon+4, w, horizon+45, 0, horizon+45,
                         fill="#193e3c", outline="", tags="wall")
        for xf, scale in ((.09, .8), (.26, 1), (.5, .72), (.9, .92)):
            x, base = int(w*xf), horizon+70
            trunk = int(h*.29*scale)
            c.create_polygon(x-8, base, x-4, base-trunk, x+4, base-trunk, x+8, base,
                             fill="#162f31", outline="", tags="wall")
            for i in range(5):
                y, r = base-trunk+int(i*trunk*.13), int((40-i*4)*scale)
                c.create_oval(x-r, y-r//2, x+r, y+r//2,
                              fill=self.theme["tree"], outline="", tags="wall")
        c.create_rectangle(0, 0, w, 48, fill="#11242b", outline="", tags="wall")
        c.create_text(22, 24, anchor="w", text="▲  MINIOS PEAK", fill="#f5f3e9",
                      font=("Segoe UI", 12, "bold"), tags="wall")
        c.tag_lower("wall")

    def update_clock(self):
        now = datetime.now()
        self.clock.configure(text=now.strftime("%a %H:%M"))
        if hasattr(self, "menu_time"):
            self.menu_time.configure(text=now.strftime("%A, %B %d  ·  %I:%M:%S %p"))
        self.root.after(1000, self.update_clock)

    def toggle_menu(self):
        if self.menu_open: self.close_menu()
        else:
            self.menu_open = True
            self.menu.place(relx=.02, rely=1, anchor="sw", y=-68, width=370)
            self.menu.lift()

    def close_menu(self):
        self.menu_open = False
        self.menu.place_forget()

    def menu_action(self, callback):
        self.close_menu()
        callback()

    def window(self, key, title, size="640x440"):
        win = self.windows.get(key)
        if win and win.winfo_exists():
            win.deiconify(); win.lift(); win.focus_force()
            return win
        win = tk.Toplevel(self.root)
        win.title(title); win.geometry(size); win.minsize(400, 280)
        self.windows[key] = win
        win.protocol("WM_DELETE_WINDOW", lambda: self.close_window(key))
        return win

    def close_window(self, key):
        win = self.windows.pop(key, None)
        if win and win.winfo_exists(): win.destroy()

    def open_notes(self, path="/home/guest/notes.txt"):
        path = self.resolve_path(path)
        self.files.setdefault(path, "")
        win = self.window("notes:"+path, "Peak Notes — "+path.rsplit("/", 1)[-1])
        if getattr(win, "ready", False): return
        win.ready = True
        top = ttk.Frame(win, padding=8); top.pack(fill="x")
        ttk.Label(top, text=path).pack(side="left")
        editor = tk.Text(win, wrap="word", font=("Segoe UI", 11), undo=True)
        editor.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        editor.insert("1.0", self.files[path])
        ttk.Button(top, text="Save", command=lambda: self.save_note(path, editor)).pack(side="right")

    def save_note(self, path, editor):
        self.files[path] = editor.get("1.0", "end-1c")
        messagebox.showinfo("Notes", "Saved to MiniOS Peak's temporary virtual files.")

    def open_calculator(self):
        win = self.window("calculator", "Peak Calculator", "370x330")
        if getattr(win, "ready", False): return
        win.ready = True
        frame = ttk.Frame(win, padding=14); frame.pack(fill="both", expand=True)
        value = tk.StringVar()
        entry = ttk.Entry(frame, textvariable=value, font=("Consolas", 18), justify="right")
        entry.pack(fill="x", pady=(0, 8))
        result = ttk.Label(frame, text="Enter an arithmetic expression")
        result.pack(fill="x", pady=4)
        grid = ttk.Frame(frame); grid.pack(fill="both", expand=True)
        keys = ("7", "8", "9", "/", "4", "5", "6", "*", "1", "2", "3", "-", "0", ".", "C", "+")
        for i, key in enumerate(keys):
            ttk.Button(grid, text=key, command=lambda k=key: value.set("" if k == "C" else value.get()+k)).grid(
                row=i//4, column=i%4, sticky="nsew", padx=2, pady=2)
        ttk.Button(grid, text="=", command=lambda: self.calculate(value, result)).grid(
            row=4, column=0, columnspan=4, sticky="nsew", padx=2, pady=2)
        for i in range(4): grid.columnconfigure(i, weight=1)
        for i in range(5): grid.rowconfigure(i, weight=1)
        entry.bind("<Return>", lambda _e: self.calculate(value, result))

    @staticmethod
    def safe_calculate(text):
        ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
               ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
               ast.Mod: operator.mod, ast.Pow: operator.pow, ast.USub: operator.neg,
               ast.UAdd: operator.pos}
        def visit(node):
            if isinstance(node, ast.Expression): return visit(node.body)
            if isinstance(node, ast.Constant) and type(node.value) in (int, float): return node.value
            if isinstance(node, ast.BinOp) and type(node.op) in ops:
                right = visit(node.right)
                if isinstance(node.op, ast.Pow) and abs(right) > 10: raise ValueError("Exponent limited to 10")
                return ops[type(node.op)](visit(node.left), right)
            if isinstance(node, ast.UnaryOp) and type(node.op) in ops: return ops[type(node.op)](visit(node.operand))
            raise ValueError("Only numbers and basic arithmetic are supported")
        if not text or len(text) > 120: raise ValueError("Expression is empty or too long")
        return visit(ast.parse(text, mode="eval"))

    def calculate(self, value, result):
        try: answer = self.safe_calculate(value.get())
        except (ValueError, SyntaxError, ZeroDivisionError, OverflowError) as exc: result.configure(text=f"Error: {exc}")
        else: value.set(str(answer)); result.configure(text=f"= {answer}")

    def open_settings(self):
        win = self.window("settings", "Peak Settings", "500x440")
        if getattr(win, "ready", False): return
        win.ready = True
        frame = ttk.Frame(win, padding=18); frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Personalization & system preview", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 12))
        ttk.Label(frame, text="Wallpaper theme").pack(anchor="w")
        for name in THEMES:
            ttk.Button(frame, text=name, command=lambda n=name: self.set_theme(n)).pack(fill="x", pady=3)
        ttk.Separator(frame).pack(fill="x", pady=10)
        ttk.Label(frame, text="About this preview", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        ttk.Label(frame, text="MiniOS Peak is a desktop simulation. Terminal commands and files are virtual; sleep/restart affect this preview only.", wraplength=430).pack(anchor="w", pady=5)
        ttk.Button(frame, text="Check browser support", command=self.browser_info).pack(anchor="w", pady=8)

    def set_theme(self, name):
        self.theme_name, self.theme = name, THEMES[name]
        self.menu.configure(bg=self.theme["panel"], highlightbackground=self.theme["accent"])
        for child in self.menu.winfo_children():
            if isinstance(child, tk.Label): child.configure(bg=self.theme["panel"])
        self.draw_wallpaper()

    def browser_info(self):
        try:
            import PySide6.QtWebEngineWidgets  # noqa: F401
            messagebox.showinfo("Kernel Browser", "Qt WebEngine is installed. Kernel Browser opens in its own window.")
        except ImportError:
            messagebox.showinfo("Kernel Browser", "Install the optional browser engine for embedded modern web pages:\n\npy -m pip install -r requirements-browser.txt\n\nWithout it, sites open in your default browser.")

    def open_browser(self):
        # A Qt WebEngine subprocess supports current sites, CSS, JavaScript,
        # video, and normal web navigation without blocking Tk's event loop.
        try:
            import PySide6.QtWebEngineWidgets  # noqa: F401
        except ImportError:
            win = self.window("browser-info", "Kernel Browser", "560x320")
            if getattr(win, "ready", False): return
            win.ready = True
            box = ttk.Frame(win, padding=20); box.pack(fill="both", expand=True)
            ttk.Label(box, text="Kernel Browser", font=("Segoe UI", 18, "bold")).pack(anchor="w", pady=(0, 8))
            ttk.Label(box, text="For embedded sites such as YouTube and Instagram, install the optional Qt WebEngine dependencies. Otherwise, pages open in your default browser.", wraplength=500).pack(anchor="w", pady=5)
            ttk.Button(box, text="Open a website in default browser", command=self.open_external_prompt).pack(anchor="w", pady=8)
            ttk.Label(box, text="Install:  py -m pip install -r requirements-browser.txt", font=("Consolas", 9)).pack(anchor="w", pady=4)
            return
        import os
        import subprocess
        from pathlib import Path
        script = Path(__file__).with_name("browser.py")
        try:
            subprocess.Popen([__import__("sys").executable, str(script)],
                             cwd=str(script.parent), close_fds=os.name != "nt")
        except OSError as exc:
            messagebox.showerror("Kernel Browser", f"Could not start browser: {exc}")

    def open_external_prompt(self):
        value = simpledialog.askstring("Open website", "Website address (https://…):", parent=self.root)
        if value:
            if not value.startswith(("https://", "http://")): value = "https://"+value
            webbrowser.open(value)

    def open_terminal(self):
        win = self.window("terminal", "Peak Terminal — Virtual", "760x500")
        if getattr(win, "ready", False): return
        win.ready = True
        frame = ttk.Frame(win, padding=8); frame.pack(fill="both", expand=True)
        out = tk.Text(frame, bg="#0b1117", fg="#d7e3ea", insertbackground="white", font=("Consolas", 10), state="disabled")
        out.pack(fill="both", expand=True)
        row = ttk.Frame(frame); row.pack(fill="x", pady=(8, 0))
        prompt = ttk.Label(row, text=f"guest@peak:{self.cwd}$"); prompt.pack(side="left", padx=(0, 6))
        entry = ttk.Entry(row, font=("Consolas", 10)); entry.pack(side="left", fill="x", expand=True)
        def write(text=""):
            out.configure(state="normal"); out.insert("end", text+"\n"); out.see("end"); out.configure(state="disabled")
        def run(_e=None):
            line = entry.get().strip(); entry.delete(0, "end")
            if not line: return "break"
            try: args = __import__("shlex").split(line)
            except ValueError as exc: write("parse error: "+str(exc)); return "break"
            cmd, words = args[0].lower(), args[1:]
            write(prompt.cget("text")+" "+line)
            if cmd in ("help", "?"):
                write("help clear echo date time uptime version pwd ls cd mkdir touch cat write rm apps browser")
                write("All files are virtual. This terminal never executes host commands.")
            elif cmd in ("clear", "cls"):
                out.configure(state="normal"); out.delete("1.0", "end"); out.configure(state="disabled")
            elif cmd == "echo": write(" ".join(words))
            elif cmd == "date": write(datetime.now().strftime("%A, %B %d, %Y"))
            elif cmd == "time": write(datetime.now().strftime("%H:%M:%S"))
            elif cmd == "uptime": write(str(datetime.now()-self.started_at).split(".")[0])
            elif cmd in ("version", "ver"): write(APP_NAME+" virtual preview")
            elif cmd == "pwd": write(self.cwd)
            elif cmd in ("ls", "dir"): write("  ".join(self.list_virtual()) or "(empty)")
            elif cmd == "cd":
                target = self.resolve_path(words[0] if words else "/home/guest")
                if target in self.directories: self.cwd = target
                else: write("cd: virtual folder not found")
            elif cmd == "mkdir": self.virtual_mkdir(words, write)
            elif cmd == "touch": self.virtual_touch(words, write)
            elif cmd == "cat": self.virtual_cat(words, write)
            elif cmd == "write": self.virtual_write(words, write)
            elif cmd in ("rm", "del"): self.virtual_rm(words, write)
            elif cmd == "apps": write("Files Notes Calculator Terminal Settings Kernel Browser Snake Fluffy Bird")
            elif cmd == "browser": self.open_browser()
            elif cmd in ("shutdown", "restart", "sleep"):
                write(f"{cmd} only controls the preview; use the Start menu for preview power options.")
            else: write(f"{cmd}: command not found. Type help.")
            prompt.configure(text=f"guest@peak:{self.cwd}$"); entry.focus_set(); return "break"
        entry.bind("<Return>", run)
        ttk.Button(row, text="Run", command=run).pack(side="left", padx=5)
        write("MiniOS Peak Terminal — virtual sandbox."); write('Type "help" for commands.')

    def resolve_path(self, value):
        if not value: return self.cwd
        import posixpath
        return posixpath.normpath(value if value.startswith("/") else posixpath.join(self.cwd, value))

    def list_virtual(self):
        import posixpath
        prefix = "/" if self.cwd == "/" else self.cwd+"/"
        names = set()
        for p in list(self.directories)+list(self.files):
            if p != self.cwd and p.startswith(prefix):
                tail = p[len(prefix):]
                if tail and "/" not in tail: names.add(tail+("/" if p in self.directories else ""))
        return sorted(names, key=str.lower)

    def virtual_mkdir(self, args, write):
        if len(args) != 1: write("usage: mkdir <folder>"); return
        path = self.resolve_path(args[0])
        import posixpath
        if path in self.directories or path in self.files: write("already exists")
        elif posixpath.dirname(path) not in self.directories: write("parent folder missing")
        else: self.directories.add(path); write("created "+path)

    def virtual_touch(self, args, write):
        if len(args) != 1: write("usage: touch <file>"); return
        path = self.resolve_path(args[0])
        import posixpath
        if posixpath.dirname(path) not in self.directories: write("parent folder missing")
        elif path in self.directories: write("that is a folder")
        else: self.files.setdefault(path, ""); write("created "+path)

    def virtual_cat(self, args, write):
        if len(args) != 1: write("usage: cat <file>"); return
        path = self.resolve_path(args[0])
        if path not in self.files: write("file not found")
        else: write(self.files[path].rstrip("\n"))

    def virtual_write(self, args, write):
        if len(args) < 2: write('usage: write <file> "text"'); return
        path = self.resolve_path(args[0])
        import posixpath
        if posixpath.dirname(path) not in self.directories: write("parent folder missing")
        elif path in self.directories: write("that is a folder")
        else: self.files[path] = " ".join(args[1:])+"\n"; write("saved "+path)

    def virtual_rm(self, args, write):
        if len(args) != 1: write("usage: rm <file>"); return
        path = self.resolve_path(args[0])
        if path in self.files: del self.files[path]; write("removed "+path)
        else: write("file not found")

    def open_files(self):
        win = self.window("files", "Peak Files", "650x460")
        if getattr(win, "ready", False): self.refresh_files(win); return
        win.ready = True
        bar = ttk.Frame(win, padding=8); bar.pack(fill="x")
        ttk.Button(bar, text="Up", command=lambda: self.file_up(win)).pack(side="left", padx=2)
        ttk.Button(bar, text="New folder", command=lambda: self.file_create(win, True)).pack(side="left", padx=2)
        ttk.Button(bar, text="New file", command=lambda: self.file_create(win, False)).pack(side="left", padx=2)
        ttk.Button(bar, text="Open / edit", command=lambda: self.file_open(win)).pack(side="left", padx=2)
        ttk.Button(bar, text="Delete", command=lambda: self.file_delete(win)).pack(side="left", padx=2)
        win.location = ttk.Label(win, text=self.cwd, padding=(10, 0)); win.location.pack(anchor="w")
        frame = ttk.Frame(win, padding=8); frame.pack(fill="both", expand=True)
        win.listbox = tk.Listbox(frame, font=("Segoe UI", 11))
        scroll = ttk.Scrollbar(frame, orient="vertical", command=win.listbox.yview)
        win.listbox.configure(yscrollcommand=scroll.set); win.listbox.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y"); win.listbox.bind("<Double-Button-1>", lambda _e: self.file_open(win))
        self.refresh_files(win)

    def refresh_files(self, win):
        win.location.configure(text=self.cwd); win.listbox.delete(0, "end")
        for name in self.list_virtual(): win.listbox.insert("end", name)

    def file_up(self, win):
        import posixpath
        self.cwd = posixpath.dirname(self.cwd.rstrip("/")) or "/"; self.refresh_files(win)

    def file_selected(self, win):
        selected = win.listbox.curselection()
        if not selected: return None
        name = win.listbox.get(selected[0]); folder = name.endswith("/")
        return self.resolve_path(name[:-1] if folder else name), folder

    def file_create(self, win, folder):
        name = simpledialog.askstring("Create", "Folder name:" if folder else "File name:", parent=win)
        if not name: return
        name = name.strip()
        if not name or "/" in name: messagebox.showerror("Create", "Use a name without slashes.", parent=win); return
        target = self.resolve_path(name)
        if target in self.files or target in self.directories: messagebox.showerror("Create", "Name already exists.", parent=win); return
        if folder: self.directories.add(target)
        else: self.files[target] = ""
        self.refresh_files(win)
        if not folder: self.open_notes(target)

    def file_open(self, win):
        item = self.file_selected(win)
        if not item: return
        path, folder = item
        if folder: self.cwd = path; self.refresh_files(win)
        else: self.open_notes(path)

    def file_delete(self, win):
        item = self.file_selected(win)
        if not item: return
        path, folder = item
        if folder: messagebox.showinfo("Delete", "Folder deletion is unavailable in this preview.", parent=win)
        elif messagebox.askyesno("Delete", "Delete this virtual file?", parent=win):
            self.files.pop(path, None); self.refresh_files(win)

    def open_snake(self):
        win = self.window("snake", "Peak Snake", "520x560")
        if getattr(win, "ready", False): return
        win.ready = True
        info = ttk.Label(win, text="Arrow keys to move · Eat the gold food · Space to restart", padding=7); info.pack()
        canvas = tk.Canvas(win, width=480, height=480, bg="#10251f", highlightthickness=0); canvas.pack(padx=10, pady=5)
        cell, cols, rows = 20, 24, 24
        state = {"snake": [(8, 10), (7, 10), (6, 10)], "direction": (1, 0), "food": (16, 10), "score": 0, "running": True}
        score = ttk.Label(win, text="Score: 0", padding=5); score.pack()
        def reset(_e=None):
            state.update(snake=[(8, 10), (7, 10), (6, 10)], direction=(1, 0), food=(16, 10), score=0, running=True)
            tick()
        def turn(dx, dy):
            if (dx, dy) != (-state["direction"][0], -state["direction"][1]): state["direction"] = (dx, dy)
        for key, direction in (("<Up>", (0, -1)), ("<Down>", (0, 1)), ("<Left>", (-1, 0)), ("<Right>", (1, 0))):
            win.bind(key, lambda _e, d=direction: turn(*d))
        win.bind("<space>", reset); win.focus_force()
        def tick():
            if not win.winfo_exists() or not state["running"]: return
            dx, dy = state["direction"]; x, y = state["snake"][0]; head = (x+dx, y+dy)
            eating = head == state["food"]
            if head[0] < 0 or head[0] >= cols or head[1] < 0 or head[1] >= rows or head in state["snake"][:-1 if not eating else None]:
                state["running"] = False; canvas.create_text(240, 240, text="GAME OVER · SPACE TO RESTART", fill="white", font=("Segoe UI", 14, "bold")); return
            state["snake"].insert(0, head)
            if eating:
                state["score"] += 1; score.configure(text=f"Score: {state['score']}")
                empty = [(a, b) for a in range(cols) for b in range(rows) if (a, b) not in state["snake"]]
                if empty: state["food"] = random.choice(empty)
            else: state["snake"].pop()
            canvas.delete("all")
            fx, fy = state["food"]; canvas.create_oval(fx*cell+3, fy*cell+3, (fx+1)*cell-3, (fy+1)*cell-3, fill="#ffc857", outline="")
            for i, (sx, sy) in enumerate(state["snake"]):
                canvas.create_rectangle(sx*cell+2, sy*cell+2, (sx+1)*cell-2, (sy+1)*cell-2, fill="#76d7a2" if i == 0 else "#33916d", outline="")
            win.after(115, tick)
        tick()

    def open_bird(self):
        win = self.window("bird", "Peak Fluffy Bird", "520x560")
        if getattr(win, "ready", False): return
        win.ready = True
        ttk.Label(win, text="Press Space or click to flap · avoid the pipes", padding=7).pack()
        canvas = tk.Canvas(win, width=480, height=480, bg="#91cde5", highlightthickness=0); canvas.pack(padx=10, pady=5)
        state = {"y": 220.0, "vy": 0.0, "pipes": [(520, random.randint(135, 275))], "score": 0, "running": True, "passed": 0}
        label = ttk.Label(win, text="Score: 0", padding=5); label.pack()
        def flap(_e=None):
            if not state["running"]: reset(); return
            state["vy"] = -7.2
        def reset(_e=None):
            state.update(y=220.0, vy=0.0, pipes=[(520, random.randint(135, 275))], score=0, running=True, passed=0)
            loop()
        win.bind("<space>", flap); canvas.bind("<Button-1>", flap); win.focus_force()
        def loop():
            if not win.winfo_exists() or not state["running"]: return
            state["vy"] += .38; state["y"] += state["vy"]
            new_pipes = []
            for px, gap in state["pipes"]:
                px -= 4
                if px < 200 and not state["passed"]:
                    state["score"] += 1; state["passed"] = 1; label.configure(text=f"Score: {state['score']}")
                if px < -60:
                    px, gap = 500, random.randint(135, 275); state["passed"] = 0
                new_pipes.append((px, gap))
                if 85 < px < 145 and not (gap-58 < state["y"] < gap+58): state["running"] = False
            state["pipes"] = new_pipes
            if state["y"] < 0 or state["y"] > 480: state["running"] = False
            canvas.delete("all")
            for px, gap in state["pipes"]:
                canvas.create_rectangle(px, 0, px+58, gap-65, fill="#2e9f68", outline="")
                canvas.create_rectangle(px, gap+65, px+58, 480, fill="#2e9f68", outline="")
            canvas.create_oval(108, state["y"]-14, 136, state["y"]+14, fill="#ffd166", outline="#9d6a27", width=2)
            if state["running"]: win.after(28, loop)
            else: canvas.create_text(240, 240, text="GAME OVER · SPACE TO RETRY", fill="#173044", font=("Segoe UI", 14, "bold"))
        def start(): loop()
        start()

    def sleep_preview(self): self.root.iconify()

    def restart_preview(self):
        if not messagebox.askyesno("Restart preview", "Restart MiniOS Peak and reset temporary files?"): return
        self.reset_files()
        for key in list(self.windows): self.close_window(key)
        messagebox.showinfo("Restarted", "MiniOS Peak preview restarted. Virtual files reset.")

    def close_preview(self):
        if messagebox.askyesno("Shut down preview", "Close MiniOS Peak? This will not shut down your computer."):
            self.root.destroy()


def main():
    root = tk.Tk()
    Peak(root)
    root.mainloop()


if __name__ == "__main__":
    main()
