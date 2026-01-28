import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2
from core.detect_face import detect_face
from core.embed_face import embed_face
from core.match_face import match_face
from utils.image_utils import crop_face
import numpy as np

def identify_from_webcam():
    """
    Identifies people from webcam feed in real-time.
    """
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Cannot open webcam")
        return

    print("Press 'q' to quit. Real-time identification active.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Convert to RGB for processing
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        try:
            # Save temp for detection
            cv2.imwrite('temp_frame.jpg', frame)

            # Detect face
            box = detect_face('temp_frame.jpg')

            # Crop
            cropped_face = crop_face(frame, box)

            # Embed
            embedding = embed_face(cropped_face)

            # Match
            identity, confidence, profile = match_face(embedding)

            # Draw rectangle and text
            x, y, w, h = box
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            text = f"{identity} ({confidence:.2f})"
            cv2.putText(frame, text, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            if profile:
                profile_text = f"Age: {profile.get('age', 'N/A')}, Occ: {profile.get('occupation', 'N/A')}"
                cv2.putText(frame, profile_text, (x, y+h+20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        except ValueError:
            # No face or multiple
            cv2.putText(frame, "No/Multiple faces", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        cv2.imshow('Face Identification', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    # Clean up temp file
    import os
    if os.path.exists('temp_frame.jpg'):
        os.remove('temp_frame.jpg')

if __name__ == "__main__":
    identify_from_webcam()