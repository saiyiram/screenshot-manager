import sys
import os
import shutil
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import tkinter as tk
from tkinter import ttk

SCREENSHOT_FOLDER = r"C:\Users\Saiyi\OneDrive\Pictures\Screenshots"

if not os.path.exists(SCREENSHOT_FOLDER):
    print("❌ Screenshots folder does not exist:")
    print(SCREENSHOT_FOLDER)
    sys.exit(1)

print("✅ Watching folder:", SCREENSHOT_FOLDER)


# =========================
# Styled Popup Window with Rename
# =========================
class ScreenshotPopup(tk.Toplevel):
    def __init__(self, master, file_path):
        super().__init__(master)
        self.file_path = file_path
        self.title("📸 Move & Rename Screenshot")
        self.geometry("450x550")
        self.configure(bg="#0F1724")
        self.attributes("-topmost", True)
        self.resizable(False, False)

        # Style setup
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TLabel", background="#0F1724", foreground="#E6EEF8", font=("Segoe UI", 11))
        style.configure("Title.TLabel", background="#0F1724", foreground="#7DD3FC", font=("Segoe UI", 18, "bold"))
        style.configure("Subtitle.TLabel", background="#0F1724", foreground="#9AA8B2", font=("Segoe UI", 10))
        style.configure("Card.TFrame", background="#071029")
        style.configure("TButton", font=("Segoe UI", 11), padding=8)
        style.map("TButton",
              background=[("active", "#2563EB")],
              foreground=[("active", "white")])
        style.configure("TRadiobutton", background="#071029", foreground="#E6EEF8", font=("Segoe UI", 11))
        style.configure("Vertical.TScrollbar", troughcolor="#0F1724", background="#164e63")

        # Title
        header_frame = tk.Frame(self, bg="#0F1724")
        header_frame.pack(fill="x", pady=(12, 6), padx=12)

        title = ttk.Label(header_frame, text="Move & Rename Screenshot", style="Title.TLabel")
        title.pack(side="left", anchor="w")

        subtitle = ttk.Label(header_frame, text="Organize your screenshots quickly", style="Subtitle.TLabel")
        subtitle.pack(side="left", padx=8, anchor="s")

        # Scrollable frame for folder selection
        folder_label = ttk.Label(self, text="Available Folders:")
        folder_label.pack(padx=20, anchor="w")

        scroll_container = tk.Frame(self, bg="#0F1724")
        scroll_container.pack(fill="both", expand=False, padx=20, pady=(5,10), ipady=5)

        canvas = tk.Canvas(scroll_container, bg="#071029", highlightthickness=0, height=170)
        scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview, style="Vertical.TScrollbar")
        scrollable_frame = tk.Frame(canvas, bg="#071029")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Folder selection variable
        self.folder_var = tk.StringVar()

        # Add folder entries with card style and hover
        for folder in os.listdir(SCREENSHOT_FOLDER):
            full_path = os.path.join(SCREENSHOT_FOLDER, folder)
            if os.path.isdir(full_path):
                folder_card = tk.Frame(scrollable_frame, bg="#071029", padx=10, pady=8, bd=1, relief="flat")
                folder_card.pack(fill="x", pady=6)
                rb = tk.Radiobutton(folder_card, text=folder, variable=self.folder_var, value=folder,
                                    bg=folder_card['bg'], fg="#E6EEF8", selectcolor="#072033",
                                    activebackground=folder_card['bg'], bd=0, highlightthickness=0,
                                    font=("Segoe UI", 11), anchor="w")
                rb.pack(side="left", anchor="w", fill="x", expand=True)

                chevron = tk.Label(folder_card, text="→", fg="#7DD3FC", bg=folder_card['bg'], font=("Segoe UI", 11, "bold"))
                chevron.pack(side="right")

                def on_enter(e, card=folder_card, radio=rb, ch=chevron):
                    card.configure(bg="#072033")
                    radio.configure(bg="#072033", activebackground="#072033")
                    ch.configure(bg="#072033")
                def on_leave(e, card=folder_card, radio=rb, ch=chevron):
                    card.configure(bg="#071029")
                    radio.configure(bg="#071029", activebackground="#071029")
                    ch.configure(bg="#071029")
                folder_card.bind("<Enter>", on_enter)
                folder_card.bind("<Leave>", on_leave)

        # Divider
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=20, pady=10)

        # New folder input
        new_label = ttk.Label(self, text="Or create a new folder:")
        new_label.pack(pady=(5, 2), padx=20, anchor="w")
        self.new_folder_input = tk.Entry(self, bg="#071029", fg="#E6EEF8", insertbackground="#E6EEF8",
                         font=("Segoe UI", 11), relief="flat", bd=2)
        self.new_folder_input.pack(fill="x", padx=20, pady=5)

        # Divider
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=20, pady=10)

        # Rename field
        rename_label = ttk.Label(self, text="Rename screenshot (optional):")
        rename_label.pack(pady=(5, 2), padx=20, anchor="w")
        original_name = os.path.basename(self.file_path)
        self.rename_input = tk.Entry(self, bg="#071029", fg="#E6EEF8", insertbackground="#E6EEF8",
                         font=("Segoe UI", 11), relief="flat", bd=2)
        self.rename_input.insert(0, original_name)
        self.rename_input.pack(fill="x", padx=20, pady=5)

        # Thumbnail preview removed per user request

        # Buttons
        btn_frame = tk.Frame(self, bg="#0F1724")
        btn_frame.pack(pady=14)

        move_btn = ttk.Button(btn_frame, text="Move", command=self.move_file)
        move_btn.pack(side="left", padx=10)

        cancel_btn = ttk.Button(btn_frame, text="Cancel", command=self.destroy)
        cancel_btn.pack(side="left", padx=10)

        preview_btn = ttk.Button(btn_frame, text="Open", command=lambda: os.startfile(self.file_path))
        preview_btn.pack(side="left", padx=10)

        # Keyboard bindings: bind Enter on popup and key input fields so Enter triggers Move
        self.bind("<Return>", lambda e: self.move_file())
        self.rename_input.bind("<Return>", lambda e: self.move_file())
        self.rename_input.bind("<KP_Enter>", lambda e: self.move_file())
        self.new_folder_input.bind("<Return>", lambda e: self.move_file())
        self.new_folder_input.bind("<KP_Enter>", lambda e: self.move_file())
        self.bind("<Escape>", lambda e: self.destroy())

        # Focus behavior
        self.rename_input.focus_set()

    def move_file(self):
        folder_name = self.folder_var.get()

        if not folder_name and self.new_folder_input.get().strip():
            folder_name = self.new_folder_input.get().strip()
            os.makedirs(os.path.join(SCREENSHOT_FOLDER, folder_name), exist_ok=True)

        if not folder_name:
            return

        destination_folder = os.path.join(SCREENSHOT_FOLDER, folder_name)
        new_name = self.rename_input.get().strip()
        if not new_name.lower().endswith(".png"):
            new_name += ".png"

        destination_path = os.path.join(destination_folder, new_name)

        try:
            shutil.move(self.file_path, destination_path)
            print("✅ Moved & renamed to:", destination_path)
        except Exception as e:
            print("❌ Error moving file:", e)

        self.destroy()


# =========================
# Folder Watcher
# =========================
class ScreenshotHandler(FileSystemEventHandler):
    def __init__(self, root):
        self.root = root

    def on_created(self, event):
        if not event.is_directory and event.src_path.lower().endswith(".png"):
            print("📸 New screenshot detected:", event.src_path)
            time.sleep(1)  # wait for file fully saved
            self.root.after(0, lambda: ScreenshotPopup(self.root, event.src_path))


# =========================
# Main App
# =========================
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()  # Hide main window

    event_handler = ScreenshotHandler(root)
    observer = Observer()
    observer.schedule(event_handler, SCREENSHOT_FOLDER, recursive=False)
    observer.start()

    print("🚀 Screenshot Manager Running...")

    try:
        root.mainloop()
    except KeyboardInterrupt:
        observer.stop()

    observer.join()