"""
IdentiFace - Professional Face Recognition System
Main entry point for the GUI application
"""

import tkinter as tk
from app.gui.main_window import IdentiFaceApp

if __name__ == "__main__":
    root = tk.Tk()
    app = IdentiFaceApp(root)
    root.mainloop()