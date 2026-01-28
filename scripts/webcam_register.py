import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2
import time
from core.detect_face import detect_face
from core.embed_face import embed_face
from utils.image_utils import crop_face
import config
import pickle

def register_from_webcam(name, num_frames=10):
    """
    Registers a person by capturing frames from webcam.
    """
    person_dir = os.path.join(config.REGISTERED_DIR, name)
    os.makedirs(person_dir, exist_ok=True)

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Cannot open webcam")
        return

    embeddings = []
    captured = 0

    print(f"Capturing {num_frames} frames for {name}. Press 'c' to capture, 'q' to quit early.")

    while captured < num_frames:
        ret, frame = cap.read()
        if not ret:
            break

        cv2.imshow('Webcam - Press c to capture', frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('c'):
            try:
                # Save temp image
                temp_path = f'temp_{captured}.jpg'
                cv2.imwrite(temp_path, frame)

                # Detect face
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
                print(f"Skipped frame: {e}")
                if os.path.exists(temp_path):
                    os.remove(temp_path)

    cap.release()
    cv2.destroyAllWindows()

    if embeddings:
        embedding_file = os.path.join(person_dir, 'embeddings.pkl')
        with open(embedding_file, 'wb') as f:
            pickle.dump(embeddings, f)
        print(f"Registered {name} with {len(embeddings)} embeddings")
    else:
        print("No valid frames captured")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Register a person using webcam")
    parser.add_argument('--name', required=True, help='Name of the person')
    parser.add_argument('--frames', type=int, default=10, help='Number of frames to capture')

    args = parser.parse_args()
    register_from_webcam(args.name, args.frames)