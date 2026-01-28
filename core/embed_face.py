from facenet_pytorch import InceptionResnetV1
import torch
import numpy as np
from PIL import Image
import torchvision.transforms as transforms
import cv2
import config

# Initialize the model once
model = None

def get_model():
    global model
    if model is None:
        model = InceptionResnetV1(pretrained='vggface2').eval()
    return model

def embed_face(face_image):
    """
    Generates embedding for a cropped face image.
    Input: numpy array of cropped face (BGR)
    Output: embedding vector (numpy array)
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

    model = get_model()
    with torch.no_grad():
        embedding = model(face_tensor).squeeze().numpy()

    return embedding