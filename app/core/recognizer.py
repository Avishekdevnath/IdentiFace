import cv2
from typing import Optional
from .detector import FaceDetector
from .embedder import FaceEmbedder
from .matcher import FaceMatcher
from ..storage.schema import RecognitionResult, FaceBox
from ..storage.repository import FaceRecognitionRepository

class FaceRecognizer:
    def __init__(self, repository: FaceRecognitionRepository):
        self.detector = FaceDetector()
        self.embedder = FaceEmbedder()
        self.matcher = FaceMatcher(repository)

    def recognize(self, image_path: str) -> RecognitionResult:
        """
        Full recognition pipeline: detect -> embed -> match
        Returns RecognitionResult
        """
        try:
            # Detect faces
            face_boxes = self.detector.detect(image_path)

            # For Phase 2, still handle single face
            if len(face_boxes) != 1:
                return RecognitionResult(
                    success=False,
                    error=f"Expected 1 face, got {len(face_boxes)}"
                )

            face_box = face_boxes[0]

            # Load and crop image
            image = cv2.imread(image_path)
            cropped_face = image[face_box.y:face_box.y+face_box.height,
                                face_box.x:face_box.x+face_box.width]

            # Generate embedding
            embedding = self.embedder.embed(cropped_face)

            # Match
            match_result = self.matcher.match(embedding)

            if match_result:
                return RecognitionResult(success=True, result=match_result, face_box=face_box)
            else:
                return RecognitionResult(success=True, result=None, face_box=face_box)  # No match found

        except ValueError as e:
            return RecognitionResult(success=False, error=str(e))
        except Exception as e:
            return RecognitionResult(success=False, error=f"Unexpected error: {str(e)}")