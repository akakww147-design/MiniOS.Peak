# MiniOS Peak

MiniOS Peak is a Python/Tkinter **desktop simulation** inspired by Everglades. It is not a replacement for Windows and does not install or modify an operating system.

## Features

- Everglades-inspired gradient marsh wallpaper, desktop shortcuts, dock, Start menu, live clock/date, and selectable themes.
- Files and Notes backed by a temporary in-memory virtual file system.
- Virtual terminal with `help`, `date`, `time`, `uptime`, `pwd`, `ls`, `cd`, `mkdir`, `touch`, `cat`, `write`, and `rm`. It never executes host shell commands.
- Safe arithmetic calculator.
- Snake and Fluffy Bird mini-games.
- Kernel Browser: optional embedded Qt WebEngine browser for modern HTML/CSS/JavaScript sites; without it, websites can open in the system's default browser.
- Start menu sleep/restart/close actions only affect the preview. No real computer shutdown command is issued.

## Run on Windows

1. Install Python 3.10 or later from [python.org](https://www.python.org/downloads/). During setup, enable **Add Python to PATH**.
2. Download the project: click **Code → Download ZIP** on this repository page and extract the ZIP.
3. Open the extracted `MiniOS.Peak-main` folder in File Explorer.
4. Click the folder address bar, type `powershell`, and press Enter.
5. Run:

   ```powershell
   py .\minios_peak.py
   ```

Tkinter is included in most standard Windows Python installations. If `py` is not recognized, reinstall Python with the launcher enabled, or try `python .\minios_peak.py`.

## Kernel Browser with modern websites

Modern sites such as YouTube and Instagram require a real browser engine; Tkinter's text widget cannot render them. The optional Kernel Browser uses Qt WebEngine:

```powershell
py -m pip install -r requirements-browser.txt
py .\minios_peak.py
```

Then select **Kernel Browser** from the desktop or Start menu. Web compatibility depends on the installed Qt WebEngine version and each site's requirements. If the optional engine is not installed, the browser opens links in your default browser instead.

## Safety and limitations

- The terminal is a simulated command interface, not PowerShell or a system shell.
- Files created in the preview are virtual and reset when the application closes.
- Sleep minimizes the preview; restart resets its temporary session; shut down closes the preview only.
- The embedded browser can load arbitrary public websites. Do not enter sensitive credentials unless you trust the site and understand that this is a beta app.
