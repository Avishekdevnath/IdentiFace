import cv2
from facenet_pytorch import MTCNN
from typing import List
from ..storage.schema import FaceBox
from ..config.settings import MAX_FACES

class FaceDetector:
    def __init__(self):
        self.detector = MTCNN(keep_all=True)

    def detect(self, image_path: str) -> List[FaceBox]:
        """
        Detect faces in an image.
        Returns list of FaceBox objects.
        Raises ValueError for errors.
        """
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not load image from {image_path}")

        # MTCNN expects RGB
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        boxes, probs = self.detector.detect(image_rgb)

        if boxes is None or len(boxes) == 0:
            raise ValueError("No faces detected in the image")

        if len(boxes) > MAX_FACES:
            raise ValueError(f"Multiple faces detected ({len(boxes)}), maximum allowed: {MAX_FACES}")

        face_boxes = []
        for box in boxes:
            x1, y1, x2, y2 = [int(v) for v in box]
            face_boxes.append(FaceBox(
                x=x1,
                y=y1,
                width=max(1, x2 - x1),
                height=max(1, y2 - y1)
            ))

        return face_boxes
