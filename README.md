# MiniOS Peak

MiniOS Peak is a Python/Tkinter desktop **simulation**, not an operating system. It does not replace Windows. The original launcher is `minios_peak.py`; the polished preview launcher is `peak_polished.py` and keeps the existing Peak apps while refining the bottom **Doc** and adding simulated terminal administration features.

## Features

- Everglades-inspired marsh wallpaper, desktop shortcuts, Start menu, live clock, and selectable themes.
- Refined bottom **Doc** with Start, Files, Notes, Terminal, Browser, and a live clock. The Doc remains a text-button dock; app icons are not part of this release.
- Files and Notes use an in-memory virtual file system.
- Virtual terminal commands: `help`, `clear`, `echo`, `date`, `time`, `uptime`, `version`, `whoami`, `id`, `sysinfo`, `pwd`, `ls`, `cd`, `mkdir`, `touch`, `cat`, `write`, `rm`, `apps`, `browser`, and `history`.
- Simulated admin mode: `sudo` toggles a preview-only admin role; `users`, `user add <name>`, and `chmod <mode> <virtual-path>` operate on virtual data only.
- Safe calculator, Snake, Fluffy Bird, settings, and Kernel Browser integration.
- Terminal admin commands never execute host shell commands, elevate Windows privileges, or change real files/permissions.

## Run on Windows

1. Install Python 3.10+ from [python.org](https://www.python.org/downloads/). Enable **Add Python to PATH** during installation.
2. Download this repository via **Code → Download ZIP**, then extract it.
3. Open the extracted `MiniOS.Peak-main` folder. Click the File Explorer address bar, type `powershell`, and press Enter.
4. Run the polished launcher:

   ```powershell
   py .\peak_polished.py
   ```

If `py` is not recognized, try `python .\peak_polished.py` or reinstall Python with the launcher enabled. To run the original desktop, use `py .\minios_peak.py`.

## Kernel Browser

For the optional embedded browser with a modern web engine:

```powershell
py -m pip install -r requirements-browser.txt
py .\peak_polished.py
```

Without the optional engine, the existing Kernel Browser fallback remains available. Web compatibility depends on Qt WebEngine and site requirements.

## Limitations

The preview's sleep minimizes the app, restart resets its temporary session, and shut down closes the preview only. It does not shut down the computer. Virtual files and virtual user/permission settings are temporary and reset when the program closes.
