import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext
from ..storage.repository import FaceRecognitionRepository
from ..core.recognizer import FaceRecognizer
from .dialogs import WebcamIdentificationWindow

class IdentifyTab:
    def __init__(self, parent, repository, recognizer):
        self.parent = parent
        self.repository = repository
        self.recognizer = recognizer

        self.frame = ttk.Frame(parent)
        self.setup_ui()

    def setup_ui(self):
        self.frame.columnconfigure(0, weight=1)
        self.frame.columnconfigure(1, weight=2)
        self.frame.rowconfigure(1, weight=1)

        title = ttk.Label(self.frame, text="Identification", font=('Arial', 12, 'bold'))
        title.grid(row=0, column=0, columnspan=2, sticky=tk.W, padx=10, pady=(10, 5))

        # Identification methods
        methods_frame = ttk.LabelFrame(self.frame, text="Methods", padding=10)
        methods_frame.grid(row=1, column=0, sticky="nsew", padx=(10, 5), pady=10)

        ttk.Button(methods_frame, text="Real-time Webcam Identification",
                  command=self.identify_webcam).pack(fill=tk.X, pady=4)
        ttk.Button(methods_frame, text="Identify from Image",
                  command=self.identify_from_image).pack(fill=tk.X, pady=4)

        # Results display
        results_frame = ttk.LabelFrame(self.frame, text="Results", padding=10)
        results_frame.grid(row=1, column=1, sticky="nsew", padx=(5, 10), pady=10)
        results_frame.rowconfigure(0, weight=1)
        results_frame.columnconfigure(0, weight=1)

        self.result_text = scrolledtext.ScrolledText(results_frame, height=15, wrap=tk.WORD, font=('Arial', 10))
        self.result_text.grid(row=0, column=0, sticky="nsew")
        self.result_text.insert(tk.END, "Select an identification method above to begin.\n")
        self.result_text.config(state=tk.DISABLED)

    def identify_from_image(self):
        """Identify from selected image"""
        file_path = filedialog.askopenfilename(
            title="Select image to identify",
            filetypes=[("Image files", "*.jpg *.jpeg *.png")]
        )
        if not file_path:
            return

        def identify_thread():
            try:
                self.log_activity("Identifying person from image...")
                result = self.recognizer.recognize(file_path)

                self.result_text.config(state=tk.NORMAL)
                self.result_text.delete(1.0, tk.END)

                if result.success:
                    if result.result:
                        from ..storage.schema import Person
                        person = result.result.person
                        name = person.name if person else result.result.person_id
                        confidence = result.result.confidence

                        self.result_text.insert(tk.END,
                            f"IDENTIFIED\n\n"
                            f"Name: {name}\n"
                            f"Confidence: {confidence:.2%}\n"
                            f"Person ID: {result.result.person_id}\n"
                        )
                        if person and (person.age or person.occupation):
                            self.result_text.insert(tk.END, "\nProfile:\n")
                            if person.age:
                                self.result_text.insert(tk.END, f"Age: {person.age}\n")
                            if person.occupation:
                                self.result_text.insert(tk.END, f"Occupation: {person.occupation}\n")
                    else:
                        self.result_text.insert(tk.END, "UNKNOWN PERSON\n\nNo match found in database.")
                else:
                    self.result_text.insert(tk.END, f"ERROR\n\n{result.error}")

                self.result_text.config(state=tk.DISABLED)
                self.log_activity("Identification complete")

            except Exception as e:
                self.show_error("Identification Error", str(e))

        import threading
        threading.Thread(target=identify_thread, daemon=True).start()

    def identify_webcam(self):
        """Real-time webcam identification"""
        webcam_window = WebcamIdentificationWindow(self.frame.winfo_toplevel(), self.recognizer, self.log_activity)
        self.frame.winfo_toplevel().wait_window(webcam_window.window)

    def log_activity(self, message):
        """Log activity (will be handled by parent)"""
        # This would be passed from main window
        pass

    def show_error(self, title, message):
        """Show error message"""
        from tkinter import messagebox
        messagebox.showerror(title, message)

