import cv2
from facenet_pytorch import MTCNN
import config

def detect_face(image_path):
    """
    Detects faces in an image.
    Input: image path
    Output: bounding box (x, y, w, h) of the single face
    Raises ValueError if 0 or >1 faces detected.
    """
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Could not load image from {image_path}")

    detector = MTCNN(keep_all=True)
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    boxes, probs = detector.detect(image_rgb)

    if boxes is None or len(boxes) == 0:
        raise ValueError("No faces detected in the image")
    elif len(boxes) > 1:
        raise ValueError("Multiple faces detected in the image")

    # Return the bounding box: x, y, width, height
    x1, y1, x2, y2 = [int(v) for v in boxes[0]]
    return [x1, y1, max(1, x2 - x1), max(1, y2 - y1)]
