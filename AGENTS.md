# AGENTS.md

## Cursor Cloud specific instructions

### Project overview

This is a Python-based mouse side-button game macro simulator (鼠标侧键游戏操作模拟程序). It listens for mouse side-button presses (Button.x1) and performs automated click sequences (right-click → right-click → left-click) with randomized delays. See `README.md` for full usage details.

### Dependencies

- Python 3.12+
- `pynput==1.7.6` (installed via `pip install -r requirements.txt`)
- `python3-dev` system package is required for building the `evdev` C extension (a transitive dependency of `pynput` on Linux)

### Running the application

```bash
export DISPLAY=:99
python3 main.py
```

**Important**: This is a GUI/desktop application that requires an X11 display. In the Cloud Agent VM (headless), you must start Xvfb first:

```bash
Xvfb :99 -screen 0 1024x768x24 &
export DISPLAY=:99
```

### Key caveats

- There are **no automated tests** in this repository — no test framework, no test files.
- There is **no linter or formatter** configured.
- There is **no build step** — the application is run directly with `python3 main.py`.
- The application runs indefinitely (listening for mouse events) until interrupted with Ctrl+C.
- `detect_mouse_button.py` is a helper utility for identifying mouse button codes; it waits for user input (Enter key) to exit.
