# Screenshot Manager

A lightweight Python utility that automatically organizes your screenshots. It watches a folder for new `.png` files and pops up a simple UI to move and rename them instantly.

## ✨ Features

- Monitors a configured folder for new screenshots.
- Popup UI to:
  - Select an existing subfolder or create a new one.
  - Optionally rename the file before moving.
  - Open the screenshot before moving.
- Keyboard shortcuts:
  - **Enter** → Move
  - **Esc** → Cancel

## 💡 Why use it

- Organize screenshots as you take them — no manual file browsing.
- Minimal dependencies, easy to customize.
- Works quietly in the background.

## 📂 Project Files

- `ss.py` — main script (watcher + popup UI).
- `README.md` — documentation.
- `requirements.txt` — optional dependency list.

## ⚙️ Requirements

- Python 3.8+
- [`watchdog`](https://pypi.org/project/watchdog/) (filesystem events)

**Optional:**

- [`pillow`](https://pypi.org/project/pillow/) — for image preview support.

## 🚀 Installation

1. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

   ```

2. Install dependencies:
   ```powershell
   pip install watchdog
   # Optional preview support:
   pip install pillow
   ```

## 🔧 Configuration

Set the folder to watch in `ss.py`:

```python
SCREENSHOT_FOLDER = r"C:\Users\<YourUser>\Pictures\Screenshots"
```

## ▶️ Usage

Run the script:

```powershell
python ss.py
```

## 🛠️ Troubleshooting

- **Folder not found** → Check `SCREENSHOT_FOLDER` and create the directory.
- **No popup** → Ensure screenshots are saved as `.png` in the watched folder.
- **Open button errors** → Confirm your default image viewer is set up.

## 🎨 Customization

- UI tweaks (colors, fonts, behavior) are in the `ScreenshotPopup` class.
- To re-enable image thumbnails, install `pillow` and restore the preview block.

## 🤝 Contributing

Feedback and small improvements are welcome. Open issues or PRs on GitHub.

## 📜 License

This project is licensed under the [MIT License](LICENSE).

## 🙌 Acknowledgements

Built with Python and the `watchdog` library.
