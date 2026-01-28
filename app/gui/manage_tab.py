import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from ..storage.repository import FaceRecognitionRepository
from ..core.recognizer import FaceRecognizer

class ManageTab:
    def __init__(self, parent, repository, recognizer):
        self.parent = parent
        self.repository = repository
        self.recognizer = recognizer
        self.refresh_callback = None

        self.frame = ttk.Frame(parent)
        self.setup_ui()

    def setup_ui(self):
        self.frame.columnconfigure(0, weight=1)
        self.frame.rowconfigure(2, weight=1)

        title = ttk.Label(self.frame, text="Management", font=('Arial', 12, 'bold'))
        title.grid(row=0, column=0, sticky=tk.W, padx=10, pady=(10, 5))

        actions_frame = ttk.Frame(self.frame)
        actions_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))

        ttk.Button(actions_frame, text="Refresh Data",
                  command=self.refresh_data).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(actions_frame, text="Clear All Data",
                  command=self.clear_all_data).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(actions_frame, text="View Database",
                  command=self.view_database).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(actions_frame, text="Settings",
                  command=self.show_settings).pack(side=tk.LEFT)

        # Status
        status_frame = ttk.LabelFrame(self.frame, text="System Status", padding=10)
        status_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))
        status_frame.rowconfigure(0, weight=1)
        status_frame.columnconfigure(0, weight=1)

        self.status_text = scrolledtext.ScrolledText(status_frame, height=10, wrap=tk.WORD)
        self.status_text.grid(row=0, column=0, sticky="nsew")
        self.status_text.insert(tk.END, "System ready.\nAll components initialized.\n")
        self.status_text.config(state=tk.DISABLED)

    def refresh_data(self):
        """Refresh all data displays"""
        if self.refresh_callback:
            self.refresh_callback()
        self.log_status("Data refreshed")

    def clear_all_data(self):
        """Clear all data with confirmation"""
        if messagebox.askyesno("Confirm", "This will delete ALL registered persons and embeddings. Continue?"):
            try:
                # Delete database file
                import os
                from ..config.settings import DB_PATH
                if os.path.exists(DB_PATH):
                    os.remove(DB_PATH)
                # Reinitialize
                self.repository._init_db()
                self.log_status("All data cleared")
                if self.refresh_callback:
                    self.refresh_callback()
            except Exception as e:
                self.show_error("Error", f"Failed to clear data: {str(e)}")

    def view_database(self):
        """Show database contents"""
        try:
            persons = self.repository.get_all_persons()
            info = f"Database Contents:\n\nPersons: {len(persons)}\n"
            for person in persons:
                embeddings = len(self.repository.get_embeddings_for_person(person.id))
                info += f"- {person.name} ({person.id}): {embeddings} embeddings\n"

            messagebox.showinfo("Database View", info)
        except Exception as e:
            self.show_error("Database Error", str(e))

    def show_settings(self):
        """Show settings dialog"""
        messagebox.showinfo("Settings", "Settings panel coming in next version!\n\nFor now, edit app/config/settings.py directly.")

    def set_refresh_callback(self, callback):
        """Set callback to refresh other tabs"""
        self.refresh_callback = callback

    def log_status(self, message):
        """Log status message"""
        import time
        timestamp = time.strftime("%H:%M:%S")
        self.status_text.config(state=tk.NORMAL)
        self.status_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.status_text.see(tk.END)
        self.status_text.config(state=tk.DISABLED)

    def show_error(self, title, message):
        """Show error message"""
        messagebox.showerror(title, message)
        self.log_status(f"ERROR: {message}")

