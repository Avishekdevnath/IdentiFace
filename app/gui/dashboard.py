import tkinter as tk
from tkinter import ttk, scrolledtext
from ..storage.repository import FaceRecognitionRepository
from ..core.recognizer import FaceRecognizer

class DashboardTab:
    def __init__(self, parent, repository, recognizer):
        self.parent = parent
        self.repository = repository
        self.recognizer = recognizer

        self.frame = ttk.Frame(parent)
        self.setup_ui()
        self.load_dashboard()

    def setup_ui(self):
        self.frame.columnconfigure(0, weight=1)
        self.frame.rowconfigure(2, weight=1)

        title = ttk.Label(self.frame, text="Dashboard", font=('Arial', 12, 'bold'))
        title.grid(row=0, column=0, sticky=tk.W, padx=10, pady=(10, 5))

        # Stats frame
        stats_frame = ttk.LabelFrame(self.frame, text="System Statistics", padding=10)
        stats_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        stats_frame.columnconfigure(0, weight=1)
        stats_frame.columnconfigure(1, weight=1)
        stats_frame.columnconfigure(2, weight=1)

        self.stats_labels = {}
        stats = ["Total Persons", "Total Embeddings", "System Status"]
        for idx, stat in enumerate(stats):
            block = ttk.Frame(stats_frame)
            block.grid(row=0, column=idx, sticky="ew", padx=5)
            ttk.Label(block, text=stat, font=('Arial', 9, 'bold')).pack(anchor=tk.W)
            self.stats_labels[stat] = ttk.Label(block, text="Loading...")
            self.stats_labels[stat].pack(anchor=tk.W)

        # Recent activity
        activity_frame = ttk.LabelFrame(self.frame, text="Recent Activity", padding=10)
        activity_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))
        activity_frame.rowconfigure(0, weight=1)
        activity_frame.columnconfigure(0, weight=1)

        self.activity_text = scrolledtext.ScrolledText(activity_frame, height=10, wrap=tk.WORD)
        self.activity_text.grid(row=0, column=0, sticky="nsew")
        self.activity_text.insert(tk.END, "Welcome to IdentiFace!\nUse the tabs to register and identify faces.\n")
        self.activity_text.config(state=tk.DISABLED)

    def load_dashboard(self):
        """Load dashboard statistics"""
        try:
            persons = self.repository.get_all_persons()
            total_embeddings = sum(len(self.repository.get_embeddings_for_person(p.id)) for p in persons)

            self.stats_labels["Total Persons"].config(text=str(len(persons)))
            self.stats_labels["Total Embeddings"].config(text=str(total_embeddings))
            self.stats_labels["System Status"].config(text="Operational")

            self.log_activity(f"Dashboard updated: {len(persons)} persons, {total_embeddings} embeddings")

        except Exception as e:
            self.show_error("Dashboard Error", f"Failed to load dashboard: {str(e)}")

    def log_activity(self, message):
        """Log activity to dashboard"""
        import time
        timestamp = time.strftime("%H:%M:%S")
        self.activity_text.config(state=tk.NORMAL)
        self.activity_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.activity_text.see(tk.END)
        self.activity_text.config(state=tk.DISABLED)

    def show_error(self, title, message):
        """Show error message"""
        from tkinter import messagebox
        messagebox.showerror(title, message)
        self.log_activity(f"ERROR: {message}")

