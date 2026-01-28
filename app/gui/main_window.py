import tkinter as tk
from tkinter import ttk, messagebox
from .dashboard import DashboardTab
from .register_tab import RegisterTab
from .identify_tab import IdentifyTab
from .manage_tab import ManageTab
from ..storage.repository import FaceRecognitionRepository
from ..core.recognizer import FaceRecognizer

class IdentiFaceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("IdentiFace - Professional Face Recognition System")
        self.root.geometry("1100x760")
        self.root.minsize(1000, 700)
        self.root.configure(bg='#f0f0f0')

        # Initialize components
        self.repository = FaceRecognitionRepository()
        self.recognizer = FaceRecognizer(self.repository)

        # Style configuration
        self.style = ttk.Style()
        try:
            self.style.theme_use('clam')
        except Exception:
            pass
        self.style.configure('TButton', font=('Arial', 10), padding=10)
        self.style.configure('TLabel', font=('Arial', 10))
        self.style.configure('Header.TLabel', font=('Arial', 16, 'bold'))
        self.style.configure('TLabelframe.Label', font=('Arial', 10, 'bold'))

        self.setup_ui()

    def setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))

        ttk.Label(header_frame, text="🖼️ IdentiFace", style='Header.TLabel').pack(side=tk.LEFT)
        ttk.Label(header_frame, text="Professional Offline Face Recognition System",
                 font=('Arial', 12)).pack(side=tk.LEFT, padx=(20, 0))

        # Notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Create tabs
        self.dashboard_tab = DashboardTab(self.notebook, self.repository, self.recognizer)
        self.register_tab = RegisterTab(self.notebook, self.repository, self.recognizer)
        self.identify_tab = IdentifyTab(self.notebook, self.repository, self.recognizer)
        self.manage_tab = ManageTab(self.notebook, self.repository, self.recognizer)

        # Add tabs to notebook
        self.notebook.add(self.dashboard_tab.frame, text="📊 Dashboard")
        self.notebook.add(self.register_tab.frame, text="➕ Register")
        self.notebook.add(self.identify_tab.frame, text="🔍 Identify")
        self.notebook.add(self.manage_tab.frame, text="⚙️ Manage")

        # Connect tab refresh callbacks
        self.register_tab.set_refresh_callback(self.dashboard_tab.load_dashboard)
        self.manage_tab.set_refresh_callback(self.dashboard_tab.load_dashboard)

    def show_error(self, title, message):
        """Show error message"""
        messagebox.showerror(title, message)
        self.dashboard_tab.log_activity(f"ERROR: {message}")
