import tkinter as tk
from tkinter import ttk, filedialog
from ..storage.repository import FaceRecognitionRepository
from ..core.recognizer import FaceRecognizer
from .dialogs import RegistrationWizard

class RegisterTab:
    def __init__(self, parent, repository, recognizer):
        self.parent = parent
        self.repository = repository
        self.recognizer = recognizer
        self.refresh_callback = None

        self.frame = ttk.Frame(parent)
        self.setup_ui()

    def setup_ui(self):
        self.frame.columnconfigure(0, weight=1)
        self.frame.columnconfigure(1, weight=2)
        self.frame.rowconfigure(1, weight=1)

        title = ttk.Label(self.frame, text="Registration", font=('Arial', 12, 'bold'))
        title.grid(row=0, column=0, columnspan=2, sticky=tk.W, padx=10, pady=(10, 5))

        # Registration methods
        methods_frame = ttk.LabelFrame(self.frame, text="Registration Methods", padding=10)
        methods_frame.grid(row=1, column=0, sticky="nsew", padx=(10, 5), pady=10)

        ttk.Button(methods_frame, text="Register with Webcam",
                  command=self.register_webcam_wizard).pack(fill=tk.X, pady=4)
        ttk.Button(methods_frame, text="Register from Images",
                  command=self.register_from_images).pack(fill=tk.X, pady=4)
        ttk.Button(methods_frame, text="Quick Register",
                  command=self.quick_register).pack(fill=tk.X, pady=4)

        # Current registrations
        list_frame = ttk.LabelFrame(self.frame, text="Registered Persons", padding=10)
        list_frame.grid(row=1, column=1, sticky="nsew", padx=(5, 10), pady=10)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        # Treeview for persons
        columns = ('ID', 'Name', 'Age', 'Occupation', 'Created')
        self.persons_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=12)

        for col in columns:
            self.persons_tree.heading(col, text=col)
            self.persons_tree.column(col, width=110)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.persons_tree.yview)
        self.persons_tree.configure(yscrollcommand=scrollbar.set)

        self.persons_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.load_persons()

    def register_webcam_wizard(self):
        """Advanced webcam registration with wizard"""
        wizard = RegistrationWizard(self.frame.winfo_toplevel(), self.repository, self.recognizer, self.log_activity, self.load_persons)
        self.frame.winfo_toplevel().wait_window(wizard.wizard_window)

    def register_from_images(self):
        """Register from image directory"""
        dir_path = filedialog.askdirectory(title="Select directory containing face images")
        if not dir_path:
            return

        name = tk.simpledialog.askstring("Person Name", "Enter person's full name:")
        if not name:
            return

        # Run in thread to avoid blocking UI
        import threading
        def register_thread():
            try:
                self.log_activity(f"Starting batch registration for {name}...")

                # Create person
                person_id = name.lower().replace(" ", "_")
                from ..storage.schema import Person
                person = Person(id=person_id, name=name)
                self.repository.save_person(person)

                count = 0
                import os
                for file in os.listdir(dir_path):
                    if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                        image_path = os.path.join(dir_path, file)
                        result = self.recognizer.recognize(image_path)

                        if result.success and result.result is None:  # No match = new person
                            # Save embedding
                            face_boxes = self.recognizer.detector.detect(image_path)
                            if len(face_boxes) == 1:
                                import cv2
                                image = cv2.imread(image_path)
                                face_box = face_boxes[0]
                                cropped = image[face_box.y:face_box.y+face_box.height,
                                              face_box.x:face_box.x+face_box.width]
                                embedding = self.recognizer.embedder.embed(cropped)
                                from ..storage.schema import Embedding
                                emb = Embedding(person_id=person_id, vector=embedding, pose=None)
                                self.repository.save_embedding(emb)
                                self.recognizer.matcher.add_embedding(person_id, embedding)
                                count += 1

                self.log_activity(f"Registered {name} with {count} embeddings")
                self.load_persons()
                if self.refresh_callback:
                    self.refresh_callback()

            except Exception as e:
                self.show_error("Registration Error", str(e))

        threading.Thread(target=register_thread, daemon=True).start()

    def quick_register(self):
        """Quick registration with basic info"""
        name = tk.simpledialog.askstring("Quick Register", "Enter person's name:")
        if name:
            from ..storage.schema import Person
            person_id = name.lower().replace(" ", "_")
            person = Person(id=person_id, name=name)
            self.repository.save_person(person)
            self.log_activity(f"Registered {name} (no embeddings yet)")
            self.load_persons()
            if self.refresh_callback:
                self.refresh_callback()

    def load_persons(self):
        """Load and display registered persons"""
        for item in self.persons_tree.get_children():
            self.persons_tree.delete(item)

        persons = self.repository.get_all_persons()
        for person in persons:
            self.persons_tree.insert('', tk.END, values=(
                person.id, person.name, person.age or 'N/A',
                person.occupation or 'N/A',
                person.created_at.strftime('%Y-%m-%d')
            ))

    def set_refresh_callback(self, callback):
        """Set callback to refresh other tabs"""
        self.refresh_callback = callback

    def log_activity(self, message):
        """Log activity (will be handled by parent)"""
        # This would be passed from main window
        pass

    def show_error(self, title, message):
        """Show error message"""
        from tkinter import messagebox
        messagebox.showerror(title, message)

