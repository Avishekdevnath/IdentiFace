import tkinter as tk
from tkinter import ttk, messagebox
import cv2
import os
import time
from ..core.pose_estimator import PoseEstimator
from ..config.settings import POSE_STABLE_FRAMES, MIN_FACE_AREA_RATIO, AUTO_CAPTURE_FREEZE_MS

class RegistrationWizard:
    def __init__(self, parent, repository, recognizer, log_callback, refresh_callback):
        self.parent = parent
        self.repository = repository
        self.recognizer = recognizer
        self.log_callback = log_callback
        self.refresh_callback = refresh_callback

        self.wizard_window = tk.Toplevel(parent)
        self.wizard_window.title("Registration Wizard")
        self.wizard_window.geometry("760x720")
        self.wizard_window.minsize(760, 720)

        self.current_step = 0
        self.person_data = {}
        self.embeddings = []
        self.cap = None
        self.webcam_running = False
        self.pose_estimator = PoseEstimator()
        self.pose_sequence = ["center", "left", "right", "up", "down", "roll_left", "roll_right"]
        self.pose_targets = {
            "center": 3,
            "left": 1,
            "right": 1,
            "up": 1,
            "down": 1,
            "roll_left": 1,
            "roll_right": 1,
        }
        self.pose_captured = {pose: 0 for pose in self.pose_sequence}
        self.current_pose_index = 0
        self.stable_count = 0
        self.auto_capture_enabled = False
        self.freeze_until = 0.0
        self.sample_photo = None
        self.last_pose_data = None
        self.last_frame = None

        self.setup_wizard()

    def setup_wizard(self):
        # Bind window close event
        self.wizard_window.protocol("WM_DELETE_WINDOW", self.close_window)
        # Steps: 1. Personal Info, 2. Capture, 3. Confirm
        self.steps = ["Personal Information", "Face Capture", "Confirmation"]

        # Header
        ttk.Label(self.wizard_window, text="Face Registration Wizard",
                 font=('Arial', 14, 'bold')).pack(pady=10)

        self.step_label = ttk.Label(self.wizard_window, text="", font=('Arial', 12))
        self.step_label.pack(pady=5)

        # Content frame
        self.content_frame = ttk.Frame(self.wizard_window)
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Navigation
        nav_frame = ttk.Frame(self.wizard_window)
        nav_frame.pack(fill=tk.X, padx=20, pady=10)

        self.back_btn = ttk.Button(nav_frame, text="<- Back", command=self.previous_step, state=tk.DISABLED)
        self.back_btn.pack(side=tk.LEFT)

        self.next_btn = ttk.Button(nav_frame, text="Next ->", command=self.next_step)
        self.next_btn.pack(side=tk.RIGHT)

        self.finish_btn = ttk.Button(nav_frame, text="Finish", command=self.finish, state=tk.DISABLED)
        self.finish_btn.pack(side=tk.RIGHT, padx=(0, 10))

        ttk.Button(nav_frame, text="Cancel", command=self.close_window).pack(side=tk.RIGHT, padx=(0, 10))

        self.show_step(0)

    def show_step(self, step):
        # Clear content
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        self.step_label.config(text=f"Step {step + 1}: {self.steps[step]}")

        if step == 0:
            self.show_personal_info()
        elif step == 1:
            self.show_capture()
        elif step == 2:
            self.show_confirmation()

        # Update navigation
        self.back_btn.config(state=tk.NORMAL if step > 0 else tk.DISABLED)
        self.next_btn.config(state=tk.NORMAL if step < 2 else tk.DISABLED)
        self.finish_btn.config(state=tk.NORMAL if step == 2 else tk.DISABLED)

    def show_personal_info(self):
        ttk.Label(self.content_frame, text="Full Name:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_entry = ttk.Entry(self.content_frame, width=30)
        self.name_entry.grid(row=0, column=1, pady=5, padx=(10, 0))

        ttk.Label(self.content_frame, text="Age:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.age_entry = ttk.Entry(self.content_frame, width=30)
        self.age_entry.grid(row=1, column=1, pady=5, padx=(10, 0))

        ttk.Label(self.content_frame, text="Occupation:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.occ_entry = ttk.Entry(self.content_frame, width=30)
        self.occ_entry.grid(row=2, column=1, pady=5, padx=(10, 0))

    def show_capture(self):
        # Main layout grid
        self.content_frame.columnconfigure(0, weight=3)
        self.content_frame.columnconfigure(1, weight=2)

        # Webcam display area
        self.webcam_frame = ttk.Frame(self.content_frame)
        self.webcam_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 15), pady=(0, 10))

        self.webcam_canvas = tk.Canvas(self.webcam_frame, bg='black', width=440, height=330, highlightthickness=0)
        self.webcam_canvas.pack(fill=tk.BOTH, expand=True)

        # Guidance area
        guidance_frame = ttk.Frame(self.content_frame)
        guidance_frame.grid(row=0, column=1, sticky="nsew", pady=(0, 10))

        ttk.Label(guidance_frame, text="Pose Guidance", font=('Arial', 11, 'bold')).pack(pady=(0, 6))
        self.pose_label = ttk.Label(guidance_frame, text="Pose: center")
        self.pose_label.pack()

        self.sample_image_label = ttk.Label(guidance_frame)
        self.sample_image_label.pack(pady=8)

        # Control buttons
        controls_frame = ttk.Frame(self.content_frame)
        controls_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(5, 5))

        self.start_webcam_btn = ttk.Button(controls_frame, text="Start Webcam",
                                          command=self.start_webcam)
        self.start_webcam_btn.pack(side=tk.LEFT, padx=(0, 8))

        self.capture_btn = ttk.Button(controls_frame, text="Capture Pose",
                                     command=self.capture_pose, state=tk.DISABLED)
        self.capture_btn.pack(side=tk.LEFT, padx=(0, 8))

        self.stop_webcam_btn = ttk.Button(controls_frame, text="Stop Webcam",
                                         command=self.stop_webcam, state=tk.DISABLED)
        self.stop_webcam_btn.pack(side=tk.LEFT)

        # Status
        self.capture_status = ttk.Label(self.content_frame, text="Click 'Start Webcam' to begin")
        self.capture_status.grid(row=2, column=0, columnspan=2, sticky="w", pady=(5, 0))

        self.captured_count = ttk.Label(self.content_frame, text="Captured: 0/9")
        self.captured_count.grid(row=3, column=0, columnspan=2, sticky="w")

        self.progress_label = ttk.Label(self.content_frame, text="")
        self.progress_label.grid(row=4, column=0, columnspan=2, sticky="w", pady=(2, 0))

        self._update_pose_guidance()

    def show_confirmation(self):
        ttk.Label(self.content_frame, text="Registration Summary:",
                 font=('Arial', 12, 'bold')).pack(pady=10)

        summary = f"Name: {self.person_data.get('name', 'N/A')}\n"
        summary += f"Age: {self.person_data.get('age', 'N/A')}\n"
        summary += f"Occupation: {self.person_data.get('occupation', 'N/A')}\n"
        summary += f"Embeddings captured: {len(self.embeddings)}"

        ttk.Label(self.content_frame, text=summary, justify=tk.LEFT).pack(pady=10)

    def next_step(self):
        if self.current_step == 0:
            # Validate personal info
            name = self.name_entry.get().strip()
            if not name:
                messagebox.showerror("Error", "Name is required")
                return
            self.person_data = {
                'name': name,
                'age': self.age_entry.get().strip() or None,
                'occupation': self.occ_entry.get().strip() or None
            }

        if self.current_step == 1:
            total_required = sum(self.pose_targets.values())
            total_captured = sum(self.pose_captured.values())
            if total_captured < total_required:
                messagebox.showerror("Error", "Please complete all pose captures before proceeding.")
                return
            self.stop_webcam()

        self.current_step += 1
        self.show_step(self.current_step)

    def previous_step(self):
        self.current_step -= 1
        self.show_step(self.current_step)

    def finish(self):
        try:
            from ..storage.schema import Person, Embedding
            person_id = self.person_data['name'].lower().replace(" ", "_")
            person = Person(
                id=person_id,
                name=self.person_data['name'],
                age=self.person_data['age'],
                occupation=self.person_data['occupation']
            )
            self.repository.save_person(person)

            for item in self.embeddings:
                vector = item['vector']
                pose = item['pose']
                emb = Embedding(person_id=person_id, vector=vector, pose=pose)
                self.repository.save_embedding(emb)
                self.recognizer.matcher.add_embedding(person_id, vector)

            self.log_callback(f"Wizard registration complete for {self.person_data['name']}")
            self.refresh_callback()
            self.wizard_window.destroy()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")

    def _reset_pose_state(self):
        self.pose_captured = {pose: 0 for pose in self.pose_sequence}
        self.current_pose_index = 0
        self.stable_count = 0
        self.auto_capture_enabled = False
        self.freeze_until = 0.0
        self.embeddings = []
        self._update_progress_label()

    def _current_pose_name(self):
        if self.current_pose_index < len(self.pose_sequence):
            return self.pose_sequence[self.current_pose_index]
        return None

    def _update_pose_guidance(self):
        pose_name = self._current_pose_name() or "done"
        self.pose_label.config(text=f"Pose: {pose_name}")
        self._load_pose_sample(pose_name)
        self._update_progress_label()

    def _load_pose_sample(self, pose_name: str):
        if pose_name not in self.pose_sequence:
            self.sample_image_label.config(image='', text="")
            self.sample_photo = None
            return

        try:
            from PIL import Image, ImageTk
            base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "assets"))
            demo_dir = base_dir
            image_path = os.path.join(demo_dir, f"{pose_name}.png")
            if not os.path.exists(image_path):
                self.sample_image_label.config(text="Sample image not found")
                return

            image = Image.open(image_path)
            image.thumbnail((200, 150))
            self.sample_photo = ImageTk.PhotoImage(image)
            self.sample_image_label.config(image=self.sample_photo, text="")
        except Exception as e:
            self.sample_image_label.config(text=f"Sample image error: {str(e)}")

    def _update_progress_label(self):
        parts = []
        for pose in self.pose_sequence:
            parts.append(f"{pose}: {self.pose_captured.get(pose, 0)}/{self.pose_targets[pose]}")
        self.progress_label.config(text=" | ".join(parts))

    def start_webcam(self):
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                raise Exception("Cannot open webcam")

            self.webcam_running = True
            self.auto_capture_enabled = False
            self.last_pose_data = None
            self.last_frame = None
            self.start_webcam_btn.config(state=tk.DISABLED)
            self.capture_btn.config(state=tk.NORMAL)
            self.stop_webcam_btn.config(state=tk.NORMAL)
            self.capture_status.config(text="Manual capture: align pose then click 'Capture Pose'.")
            self._reset_pose_state()
            self._update_pose_guidance()

            self.update_webcam_frame()

        except Exception as e:
            messagebox.showerror("Webcam Error", f"Failed to start webcam: {str(e)}")

    def stop_webcam(self):
        self.webcam_running = False
        self.auto_capture_enabled = False
        if self.cap:
            self.cap.release()
        try:
            if hasattr(self, 'start_webcam_btn') and self.start_webcam_btn.winfo_exists():
                self.start_webcam_btn.config(state=tk.NORMAL)
            if hasattr(self, 'capture_btn') and self.capture_btn.winfo_exists():
                self.capture_btn.config(state=tk.DISABLED)
            if hasattr(self, 'stop_webcam_btn') and self.stop_webcam_btn.winfo_exists():
                self.stop_webcam_btn.config(state=tk.DISABLED)
            if hasattr(self, 'capture_status') and self.capture_status.winfo_exists():
                self.capture_status.config(text="Webcam stopped")
            if hasattr(self, 'webcam_canvas') and self.webcam_canvas.winfo_exists():
                self.webcam_canvas.delete("all")
        except Exception:
            pass

    def update_webcam_frame(self):
        if not self.webcam_running or not self.cap:
            return

        try:
            ret, frame = self.cap.read()
            if ret:
                self.last_frame = frame
                display_frame = frame.copy()
                if self.last_pose_data:
                    yaw = self.last_pose_data.get("yaw", 0.0)
                    pitch = self.last_pose_data.get("pitch", 0.0)
                    roll = self.last_pose_data.get("roll", 0.0)
                    cv2.putText(
                        display_frame,
                        f"Yaw {yaw:.1f}  Pitch {pitch:.1f}  Roll {roll:.1f}",
                        (10, 25),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 0),
                        2,
                        cv2.LINE_AA,
                    )
                frame_rgb = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)

                canvas_w = max(1, self.webcam_canvas.winfo_width())
                canvas_h = max(1, self.webcam_canvas.winfo_height())
                frame_h, frame_w = frame_rgb.shape[:2]
                frame_aspect = frame_w / frame_h
                canvas_aspect = canvas_w / canvas_h

                if canvas_aspect > frame_aspect:
                    new_h = canvas_h
                    new_w = int(new_h * frame_aspect)
                else:
                    new_w = canvas_w
                    new_h = int(new_w / frame_aspect)

                frame_resized = cv2.resize(frame_rgb, (new_w, new_h))

                from PIL import Image, ImageTk
                pil_image = Image.fromarray(frame_resized)
                photo = ImageTk.PhotoImage(pil_image)

                x = (canvas_w - new_w) // 2
                y = (canvas_h - new_h) // 2
                self.webcam_canvas.delete("all")
                self.webcam_canvas.create_image(x, y, image=photo, anchor=tk.NW)
                self.webcam_canvas.photo = photo

                # Update pose data for guidance text
                self._process_pose_frame(frame)

        except Exception as e:
            self.capture_status.config(text=f"Error: {str(e)}")

        if self.webcam_running:
            self.wizard_window.after(30, self.update_webcam_frame)

    def _process_pose_frame(self, frame):
        now = time.time()
        if now < self.freeze_until:
            return

        pose_name = self._current_pose_name()
        if not pose_name:
            self.capture_status.config(text="All poses captured. Proceed to next step.")
            self.auto_capture_enabled = False
            return

        pose_data = self.pose_estimator.estimate(frame)
        if not pose_data:
            self.last_pose_data = None
            self.stable_count = 0
            self.capture_status.config(text="No face detected. Align your face.")
            return

        self.last_pose_data = pose_data
        yaw = pose_data['yaw']
        pitch = pose_data['pitch']
        roll = pose_data['roll']
        face_box = pose_data['face_box']

        frame_h, frame_w = frame.shape[:2]
        face_area = max(1, face_box['width']) * max(1, face_box['height'])
        frame_area = max(1, frame_w * frame_h)
        area_ratio = face_area / frame_area

        if area_ratio < MIN_FACE_AREA_RATIO:
            self.stable_count = 0
            self.capture_status.config(text="Move closer to the camera.")
            return

        is_valid = self.pose_estimator.is_pose_valid(yaw, pitch, roll, pose_name)
        feedback = self.pose_estimator.get_pose_feedback(yaw, pitch, roll, pose_name)

        if is_valid:
            self.stable_count += 1
            self.capture_status.config(
                text=f"Hold... ({self.stable_count}/{POSE_STABLE_FRAMES}) | "
                     f"Y:{yaw:.1f} P:{pitch:.1f} R:{roll:.1f}"
            )
        else:
            self.stable_count = 0
            self.capture_status.config(
                text=f"{feedback} | Y:{yaw:.1f} P:{pitch:.1f} R:{roll:.1f}"
            )

    def capture_pose(self):
        if not self.webcam_running or self.last_frame is None:
            messagebox.showerror("Capture Error", "Webcam is not active.")
            return

        pose_name = self._current_pose_name()
        if not pose_name:
            self.capture_status.config(text="All poses captured. Proceed to next step.")
            return

        pose_data = self.pose_estimator.estimate(self.last_frame)
        if not pose_data:
            self.capture_status.config(text="No face detected. Align your face.")
            return

        self.last_pose_data = pose_data
        yaw = pose_data['yaw']
        pitch = pose_data['pitch']
        roll = pose_data['roll']
        face_box = pose_data['face_box']

        is_valid = self.pose_estimator.is_pose_valid(yaw, pitch, roll, pose_name)
        feedback = self.pose_estimator.get_pose_feedback(yaw, pitch, roll, pose_name)

        if not is_valid:
            self.capture_status.config(
                text=f"{feedback} | Y:{yaw:.1f} P:{pitch:.1f} R:{roll:.1f}"
            )
            return

        self._capture_current_pose(self.last_frame, face_box, pose_name)

    def _capture_current_pose(self, frame, face_box, pose_name):
        try:
            x = max(0, face_box['x'])
            y = max(0, face_box['y'])
            w = max(1, face_box['width'])
            h = max(1, face_box['height'])
            cropped = frame[y:y + h, x:x + w]
            if cropped.size == 0:
                self.capture_status.config(text="Capture failed. Adjust position.")
                return

            embedding = self.recognizer.embedder.embed(cropped)
            self.embeddings.append({"vector": embedding, "pose": pose_name})

            self.pose_captured[pose_name] += 1
            total_required = sum(self.pose_targets.values())
            total_captured = sum(self.pose_captured.values())
            self.captured_count.config(text=f"Captured: {total_captured}/{total_required}")

            self.stable_count = 0
            self.freeze_until = time.time() + (AUTO_CAPTURE_FREEZE_MS / 1000.0)
            self.capture_status.config(text=f"Captured {pose_name}.")

            if self.pose_captured[pose_name] >= self.pose_targets[pose_name]:
                self._advance_pose()
            else:
                self._update_progress_label()

        except Exception as e:
            self.capture_status.config(text=f"Capture error: {str(e)}")

    def _advance_pose(self):
        self.current_pose_index += 1
        if self.current_pose_index >= len(self.pose_sequence):
            self.capture_status.config(text="All poses captured. Proceed to next step.")
            self.auto_capture_enabled = False
        self._update_pose_guidance()

    def close_window(self):
        self.stop_webcam()
        self.wizard_window.destroy()

    def __del__(self):
        """Cleanup on destruction"""
        try:
            self.stop_webcam()
        except Exception:
            pass

class WebcamIdentificationWindow:
    def __init__(self, parent, recognizer, log_callback):
        self.parent = parent
        self.recognizer = recognizer
        self.log_callback = log_callback

        self.window = tk.Toplevel(parent)
        self.window.title("Real-time Face Identification")
        self.window.geometry("800x600")

        self.running = False
        self.running_identification = False
        self.cap = None
        self.box_id = None  # For bounding box rectangle

        self.setup_ui()
        self.start_webcam()

    def setup_ui(self):
        # Video frame
        self.video_frame = ttk.Frame(self.window)
        self.video_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Canvas for video
        self.canvas = tk.Canvas(self.video_frame, bg='black')
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Control frame
        control_frame = ttk.Frame(self.window)
        control_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        self.start_btn = ttk.Button(control_frame, text="▶️ Start", command=self.start_identification)
        self.start_btn.pack(side=tk.LEFT, padx=(0, 5))

        self.stop_btn = ttk.Button(control_frame, text="⏹️ Stop", command=self.stop_identification, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(control_frame, text="❌ Close", command=self.close_window).pack(side=tk.RIGHT)

        # Status
        self.status_label = ttk.Label(control_frame, text="Webcam ready - Click Start to begin identification")
        self.status_label.pack(side=tk.LEFT, expand=True)

        # Results display
        results_frame = ttk.LabelFrame(self.window, text="Identification Results", padding=5)
        results_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        self.result_text = tk.Text(results_frame, height=4, wrap=tk.WORD, font=('Arial', 10),
                                  state=tk.DISABLED, bg=self.window.cget('bg'), relief=tk.FLAT)
        self.result_text.pack(fill=tk.X)

    def start_webcam(self):
        """Initialize webcam"""
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                raise Exception("Cannot open webcam")

            self.running = True
            self.update_frame()

        except Exception as e:
            messagebox.showerror("Webcam Error", f"Failed to start webcam: {str(e)}")
            self.window.destroy()

    def update_frame(self):
        """Update video frame"""
        if not self.running or not self.cap:
            return

        ret, frame = self.cap.read()
        if ret:
            # Convert to RGB for display
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Resize to fit canvas
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()

            if canvas_width > 1 and canvas_height > 1:
                # Calculate aspect ratio
                frame_height, frame_width = frame_rgb.shape[:2]
                aspect_ratio = frame_width / frame_height

                if canvas_width / canvas_height > aspect_ratio:
                    new_height = canvas_height
                    new_width = int(new_height * aspect_ratio)
                else:
                    new_width = canvas_width
                    new_height = int(new_width / aspect_ratio)

                frame_resized = cv2.resize(frame_rgb, (new_width, new_height))

                # Convert to PhotoImage
                from PIL import Image, ImageTk
                pil_image = Image.fromarray(frame_resized)
                photo = ImageTk.PhotoImage(pil_image)

                # Center on canvas
                x = (canvas_width - new_width) // 2
                y = (canvas_height - new_height) // 2

                self.canvas.create_image(x, y, image=photo, anchor=tk.NW)
                self.canvas.photo = photo  # Keep reference

        # Schedule next update
        if self.running:
            self.window.after(30, self.update_frame)  # ~30 FPS

    def start_identification(self):
        """Start real-time identification"""
        self.running_identification = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_label.config(text="🔍 Identifying... Look at the camera")
        self.log_callback("Real-time webcam identification started")

        # Start identification loop
        self.identify_frame()

    def stop_identification(self):
        """Stop identification"""
        self.running_identification = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Identification stopped")
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, "No identification yet")
        self.result_text.config(state=tk.DISABLED, fg='black')
        self.clear_bounding_box()

    def identify_frame(self):
        """Identify current frame"""
        if not self.running_identification or not self.cap:
            return

        try:
            ret, frame = self.cap.read()
            if ret:
                # Save frame temporarily for processing
                cv2.imwrite('temp_webcam.jpg', frame)

                # Recognize
                result = self.recognizer.recognize('temp_webcam.jpg')

                if result.success:
                    if result.result:
                        from ..storage.schema import Person
                        person = result.result.person
                        name = person.name if person else result.result.person_id
                        confidence = result.result.confidence

                        # Build result text with profile info
                        result_text = f"✅ {name} ({confidence:.1%})"
                        if result.result.person:
                            profile_parts = []
                            if result.result.person.age:
                                profile_parts.append(f"Age: {result.result.person.age}")
                            if result.result.person.occupation:
                                profile_parts.append(f"Occ: {result.result.person.occupation}")
                            if profile_parts:
                                result_text += f"\n{' | '.join(profile_parts)}"

                        self.result_text.config(state=tk.NORMAL)
                        self.result_text.delete(1.0, tk.END)
                        self.result_text.insert(tk.END, result_text)
                        self.result_text.config(state=tk.DISABLED, fg='green')
                    else:
                        self.result_text.config(state=tk.NORMAL)
                        self.result_text.delete(1.0, tk.END)
                        self.result_text.insert(tk.END, "❌ Unknown person")
                        self.result_text.config(state=tk.DISABLED, fg='red')

                    # Draw bounding box on canvas
                    if result.face_box:
                        self.draw_bounding_box(result.face_box)

                else:
                    self.result_text.config(state=tk.NORMAL)
                    self.result_text.delete(1.0, tk.END)
                    self.result_text.insert(tk.END, f"⚠️ {result.error}")
                    self.result_text.config(state=tk.DISABLED, fg='orange')
                    # Clear bounding box
                    self.clear_bounding_box()

                # Clean up temp file
                if os.path.exists('temp_webcam.jpg'):
                    os.unlink('temp_webcam.jpg')

        except Exception as e:
            self.result_text.config(state=tk.NORMAL)
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, f"Error: {str(e)}")
            self.result_text.config(state=tk.DISABLED, fg='red')

        # Schedule next identification (every 500ms)
        if self.running_identification:
            self.window.after(500, self.identify_frame)

    def draw_bounding_box(self, face_box):
        """Draw bounding box on canvas"""
        # Clear previous box
        self.clear_bounding_box()

        # Get canvas dimensions
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        if canvas_width <= 1 or canvas_height <= 1:
            return

        # Calculate scaling factors (assuming frame is resized to fit canvas)
        frame_height, frame_width = 480, 640  # Typical webcam resolution
        scale_x = canvas_width / frame_width
        scale_y = canvas_height / frame_height
        scale = min(scale_x, scale_y)

        # Calculate box position on canvas
        x1 = int(face_box.x * scale)
        y1 = int(face_box.y * scale)
        x2 = int((face_box.x + face_box.width) * scale)
        y2 = int((face_box.y + face_box.height) * scale)

        # Center the frame on canvas
        offset_x = (canvas_width - frame_width * scale) // 2
        offset_y = (canvas_height - frame_height * scale) // 2

        x1 += offset_x
        y1 += offset_y
        x2 += offset_x
        y2 += offset_y

        # Draw rectangle
        self.box_id = self.canvas.create_rectangle(x1, y1, x2, y2,
                                                 outline='red', width=3)

    def clear_bounding_box(self):
        """Clear bounding box from canvas"""
        if self.box_id:
            self.canvas.delete(self.box_id)
            self.box_id = None

    def close_window(self):
        """Close the webcam window"""
        self.running = False
        self.running_identification = False

        if self.cap:
            self.cap.release()

        # Clean up
        if os.path.exists('temp_webcam.jpg'):
            os.unlink('temp_webcam.jpg')

        self.window.destroy()
