from facenet_pytorch import InceptionResnetV1
import torch
import numpy as np
from typing import List
from PIL import Image
import cv2
import torchvision.transforms as transforms
from ..storage.schema import FaceBox

class FaceEmbedder:
    def __init__(self):
        self.model = None

    def _get_model(self):
        if self.model is None:
            self.model = InceptionResnetV1(pretrained='vggface2').eval()
        return self.model

    def embed(self, face_image: np.ndarray) -> List[float]:
        """
        Generate embedding for a face image.
        Input: cropped face as numpy array (BGR)
        Output: embedding vector as list of floats
        """
        if not isinstance(face_image, np.ndarray):
            raise ValueError("face_image must be a numpy array")

        # Convert BGR to RGB
        face_rgb = cv2.cvtColor(face_image, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(face_rgb)

        # Preprocess
        preprocess = transforms.Compose([
            transforms.Resize((160, 160)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])
        face_tensor = preprocess(pil_image).unsqueeze(0)

        model = self._get_model()
        with torch.no_grad():
            embedding = model(face_tensor).squeeze().numpy()

        return embedding.tolist()