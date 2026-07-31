import sys
import os
import shutil
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import tkinter as tk
from tkinter import ttk, messagebox

SCREENSHOT_FOLDER = r"C:\Users\Saiyi\Pictures\Screenshots"

if not os.path.exists(SCREENSHOT_FOLDER):
    print("❌ Screenshots folder does not exist:", SCREENSHOT_FOLDER)
    sys.exit(1)


# ==========================================
# Refactored Modern UI Window
# ==========================================
class ModernScreenshotPopup(tk.Toplevel):
    def __init__(self, master, file_path):
        super().__init__(master)
        self.file_path = file_path
        
        # Window setup
        self.title("Screenshot Manager")
        self.geometry("440x540")
        self.configure(bg="#121824")  # Modern soft dark theme background
        self.attributes("-topmost", True)
        self.resizable(False, False)

        # Color Palette (60-30-10 Rule)
        self.COLORS = {
            "bg": "#121824",
            "card_bg": "#1A2333",
            "card_hover": "#243047",
            "text_primary": "#F1F5F9",
            "text_secondary": "#94A3B8",
            "accent_primary": "#2563EB",  # Primary CTA Blue
            "accent_hover": "#1D4ED8",
            "border": "#2E3B52"
        }

        # Setup modern ttk styles
        self._setup_styles()
        
        # Build UI Structure
        self._create_header()
        self._create_rename_section()
        self._create_folder_section()
        self._create_actions()

        # Keyboard bindings
        self.bind("<Return>", lambda e: self.move_file())
        self.bind("<Escape>", lambda e: self.destroy())

        # Focus setup
        self.filename_entry.focus_set()
        self.filename_entry.selection_range(0, tk.END)

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        
        # Configure scrollbar style
        style.configure("Clean.Vertical.TScrollbar",
                        troughcolor=self.COLORS["bg"],
                        background=self.COLORS["border"],
                        bordercolor=self.COLORS["bg"],
                        arrowcolor=self.COLORS["text_secondary"],
                        relief="flat")

    def _create_header(self):
        header_frame = tk.Frame(self, bg=self.COLORS["bg"], padx=20, pady=16)
        header_frame.pack(fill="x")

        title = tk.Label(
            header_frame, 
            text="New Screenshot Captured", 
            fg=self.COLORS["text_primary"], 
            bg=self.COLORS["bg"],
            font=("Segoe UI Variable Display", 14, "bold")
        )
        title.pack(anchor="w")

        subtitle = tk.Label(
            header_frame, 
            text="Choose a destination folder and rename your file.", 
            fg=self.COLORS["text_secondary"], 
            bg=self.COLORS["bg"],
            font=("Segoe UI", 9)
        )
        subtitle.pack(anchor="w", pady=(2, 0))

    def _create_rename_section(self):
        container = tk.Frame(self, bg=self.COLORS["bg"], padx=20)
        container.pack(fill="x", pady=(0, 12))

        label = tk.Label(
            container, text="FILE NAME", 
            fg=self.COLORS["text_secondary"], bg=self.COLORS["bg"], 
            font=("Segoe UI", 8, "bold")
        )
        label.pack(anchor="w", pady=(0, 4))

        entry_frame = tk.Frame(container, bg=self.COLORS["border"], bd=1, relief="flat")
        entry_frame.pack(fill="x")

        filename, self.file_ext = os.path.splitext(os.path.basename(self.file_path))

        self.filename_entry = tk.Entry(
            entry_frame, 
            bg=self.COLORS["card_bg"], 
            fg=self.COLORS["text_primary"],
            insertbackground=self.COLORS["text_primary"],
            font=("Segoe UI", 10), 
            bd=6, 
            relief="flat"
        )
        self.filename_entry.insert(0, filename)
        self.filename_entry.pack(side="left", fill="x", expand=True)

        ext_label = tk.Label(
            entry_frame, 
            text=self.file_ext, 
            fg=self.COLORS["text_secondary"], 
            bg=self.COLORS["card_bg"],
            font=("Segoe UI", 10),
            padx=8
        )
        ext_label.pack(side="right")

    def _create_folder_section(self):
        container = tk.Frame(self, bg=self.COLORS["bg"], padx=20)
        container.pack(fill="both", expand=True)

        label = tk.Label(
            container, text="DESTINATION FOLDER", 
            fg=self.COLORS["text_secondary"], bg=self.COLORS["bg"], 
            font=("Segoe UI", 8, "bold")
        )
        label.pack(anchor="w", pady=(0, 4))

        # Folder selection scrollbox container
        scroll_frame = tk.Frame(container, bg=self.COLORS["card_bg"], bd=1, relief="flat")
        scroll_frame.pack(fill="both", expand=True)

        canvas = tk.Canvas(scroll_frame, bg=self.COLORS["card_bg"], highlightthickness=0, height=140)
        scrollbar = ttk.Scrollbar(scroll_frame, orient="vertical", command=canvas.yview, style="Clean.Vertical.TScrollbar")
        self.folder_list_frame = tk.Frame(canvas, bg=self.COLORS["card_bg"])

        self.folder_list_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.folder_list_frame, anchor="nw", width=380)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=4, pady=4)
        scrollbar.pack(side="right", fill="y", pady=4)

        # 💡 FIX 1: Initialize Stringvar with None/empty state initially
        self.selected_folder = tk.StringVar(value="")
        self._populate_folders()

        # Create new folder section
        new_folder_frame = tk.Frame(container, bg=self.COLORS["bg"])
        new_folder_frame.pack(fill="x", pady=(10, 0))

        self.new_folder_entry = tk.Entry(
            new_folder_frame, 
            bg=self.COLORS["card_bg"], 
            fg=self.COLORS["text_primary"],
            insertbackground=self.COLORS["text_primary"],
            font=("Segoe UI", 10), 
            bd=6, 
            relief="flat"
        )
        self.new_folder_entry.pack(fill="x")
        self.new_folder_entry.insert(0, "+ Create new folder...")
        
        # Placeholder & Selection interactions
        self.new_folder_entry.bind("<FocusIn>", self._clear_placeholder)
        self.new_folder_entry.bind("<FocusOut>", self._add_placeholder)
        # 💡 FIX 2: Deselect radio buttons when typing a custom folder name
        self.new_folder_entry.bind("<KeyRelease>", self._on_custom_folder_type)

    def _populate_folders(self):
        folders = [f for f in os.listdir(SCREENSHOT_FOLDER) if os.path.isdir(os.path.join(SCREENSHOT_FOLDER, f))]
        
        if not folders:
            no_folders = tk.Label(self.folder_list_frame, text="No subfolders found", fg=self.COLORS["text_secondary"], bg=self.COLORS["card_bg"], font=("Segoe UI", 9))
            no_folders.pack(pady=20)
            return

        # 💡 FIX 3: Default selection to the first folder to avoid all-selected look
        self.selected_folder.set(folders[0])

        for folder in folders:
            rb = tk.Radiobutton(
                self.folder_list_frame,
                text=f"📁  {folder}",
                variable=self.selected_folder,
                value=folder,
                bg=self.COLORS["card_bg"],
                fg=self.COLORS["text_primary"],
                activebackground=self.COLORS["card_hover"],
                activeforeground=self.COLORS["text_primary"],
                selectcolor=self.COLORS["card_bg"],
                font=("Segoe UI", 10),
                anchor="w",
                bd=0,
                padx=8,
                pady=6,
                command=self._on_radio_select  # Clear custom text input on click
            )
            rb.pack(fill="x", pady=2)

    def _on_radio_select(self):
        # Reset custom folder entry back to placeholder when clicking an existing folder
        if self.new_folder_entry.get() != "+ Create new folder...":
            self.new_folder_entry.delete(0, tk.END)
            self.new_folder_entry.insert(0, "+ Create new folder...")

    def _on_custom_folder_type(self, e):
        # Deselect radio buttons when user starts typing a new folder name
        if self.new_folder_entry.get().strip() and self.new_folder_entry.get() != "+ Create new folder...":
            self.selected_folder.set("")

    def _clear_placeholder(self, e):
        if self.new_folder_entry.get() == "+ Create new folder...":
            self.new_folder_entry.delete(0, tk.END)

    def _add_placeholder(self, e):
        if not self.new_folder_entry.get().strip():
            self.new_folder_entry.insert(0, "+ Create new folder...")

    def _create_actions(self):
        actions_frame = tk.Frame(self, bg=self.COLORS["bg"], padx=20, pady=16)
        actions_frame.pack(fill="x", side="bottom")

        # Secondary Actions (Left side)
        open_btn = tk.Button(
            actions_frame, text="Open File", command=self._open_file,
            bg=self.COLORS["card_bg"], fg=self.COLORS["text_primary"],
            activebackground=self.COLORS["card_hover"], activeforeground=self.COLORS["text_primary"],
            font=("Segoe UI", 9, "bold"), bd=0, padx=12, pady=6, cursor="hand2"
        )
        open_btn.pack(side="left")

        # Primary Action (Right side - Move & Save)
        move_btn = tk.Button(
            actions_frame, text="Move Screenshot", command=self.move_file,
            bg=self.COLORS["accent_primary"], fg="white",
            activebackground=self.COLORS["accent_hover"], activeforeground="white",
            font=("Segoe UI", 9, "bold"), bd=0, padx=16, pady=6, cursor="hand2"
        )
        move_btn.pack(side="right")

        cancel_btn = tk.Button(
            actions_frame, text="Cancel", command=self.destroy,
            bg=self.COLORS["bg"], fg=self.COLORS["text_secondary"],
            activebackground=self.COLORS["bg"], activeforeground=self.COLORS["text_primary"],
            font=("Segoe UI", 9), bd=0, padx=12, pady=6, cursor="hand2"
        )
        cancel_btn.pack(side="right", padx=(0, 8))

    def _open_file(self):
        os.startfile(self.file_path)

    def move_file(self):
        target_folder = self.selected_folder.get()
        new_folder_input = self.new_folder_entry.get().strip()

        # Handle custom folder creation
        if new_folder_input and new_folder_input != "+ Create new folder...":
            target_folder = new_folder_input
            os.makedirs(os.path.join(SCREENSHOT_FOLDER, target_folder), exist_ok=True)

        if not target_folder:
            messagebox.showwarning("Select Folder", "Please select or create a folder before moving.")
            return

        destination_folder = os.path.join(SCREENSHOT_FOLDER, target_folder)
        clean_filename = self.filename_entry.get().strip()
        
        if not clean_filename:
            messagebox.showwarning("Invalid Name", "Filename cannot be empty.")
            return

        final_filename = clean_filename + self.file_ext
        destination_path = os.path.join(destination_folder, final_filename)

        try:
            shutil.move(self.file_path, destination_path)
            print("✅ Moved & renamed to:", destination_path)
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to move file: {e}")


# ==========================================
# Folder Watcher
# ==========================================
class ScreenshotHandler(FileSystemEventHandler):
    def __init__(self, root):
        self.root = root

    def on_created(self, event):
        if not event.is_directory and event.src_path.lower().endswith(".png"):
            print("📸 New screenshot detected:", event.src_path)
            time.sleep(0.5)  # Short delay ensuring complete file write
            self.root.after(0, lambda: ModernScreenshotPopup(self.root, event.src_path))


# ==========================================
# Main App
# ==========================================
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()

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