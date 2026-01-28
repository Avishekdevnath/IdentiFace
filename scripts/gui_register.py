import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk
from tkinter import messagebox
import cv2
import json
import pickle
from core.detect_face import detect_face
from core.embed_face import embed_face
from utils.image_utils import crop_face
import config

class RegistrationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Face Registration")
        self.root.geometry("400x300")

        # Fields
        tk.Label(root, text="Name:").pack(pady=5)
        self.name_entry = tk.Entry(root)
        self.name_entry.pack(pady=5)

        tk.Label(root, text="Age:").pack(pady=5)
        self.age_entry = tk.Entry(root)
        self.age_entry.pack(pady=5)

        tk.Label(root, text="Occupation:").pack(pady=5)
        self.occ_entry = tk.Entry(root)
        self.occ_entry.pack(pady=5)

        tk.Button(root, text="Start Webcam Registration", command=self.start_registration).pack(pady=20)

        self.cap = None

    def start_registration(self):
        name = self.name_entry.get().strip()
        age = self.age_entry.get().strip()
        occ = self.occ_entry.get().strip()

        if not name:
            messagebox.showerror("Error", "Name is required")
            return

        # Save profile
        person_dir = os.path.join(config.REGISTERED_DIR, name)
        os.makedirs(person_dir, exist_ok=True)

        profile = {
            "name": name,
            "age": age,
            "occupation": occ
        }
        with open(os.path.join(person_dir, 'profile.json'), 'w') as f:
            json.dump(profile, f)

        # Start webcam capture
        self.capture_embeddings(name, person_dir)

    def capture_embeddings(self, name, person_dir):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            messagebox.showerror("Error", "Cannot open webcam")
            return

        embeddings = []
        captured = 0
        num_frames = 10

        messagebox.showinfo("Info", f"Capturing {num_frames} frames for {name}. Press 'c' to capture, 'q' to quit.")

        while captured < num_frames:
            ret, frame = self.cap.read()
            if not ret:
                break

            cv2.imshow('Webcam - Press c to capture', frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('c'):
                try:
                    # Save temp
                    temp_path = 'temp.jpg'
                    cv2.imwrite(temp_path, frame)

                    # Detect
                    box = detect_face(temp_path)

                    # Crop
                    cropped_face = crop_face(frame, box)

                    # Embed
                    embedding = embed_face(cropped_face)
                    embeddings.append(embedding)

                    captured += 1
                    print(f"Captured {captured}/{num_frames}")

                    os.remove(temp_path)

                except ValueError as e:
                    print(f"Skipped: {e}")
                    if os.path.exists(temp_path):
                        os.remove(temp_path)

        self.cap.release()
        cv2.destroyAllWindows()

        # Clean up any remaining windows
        cv2.waitKey(1)
        cv2.destroyAllWindows()

        if embeddings:
            embedding_file = os.path.join(person_dir, 'embeddings.pkl')
            with open(embedding_file, 'wb') as f:
                pickle.dump(embeddings, f)
            messagebox.showinfo("Success", f"Registered {name} with {len(embeddings)} embeddings")
            self.root.destroy()  # Close the registration window
        else:
            messagebox.showerror("Error", "No valid frames captured")

if __name__ == "__main__":
    root = tk.Tk()
    app = RegistrationApp(root)
    root.mainloop()