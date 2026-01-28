import cv2
import numpy as np

def crop_face(image, box):
    """
    Crops the face from the image using the bounding box.
    Input: image (numpy array), box (x, y, w, h)
    Output: cropped face image (numpy array)
    """
    x, y, w, h = box
    # Ensure coordinates are within image bounds
    h_img, w_img = image.shape[:2]
    x = max(0, x)
    y = max(0, y)
    w = min(w, w_img - x)
    h = min(h, h_img - y)
    cropped = image[y:y+h, x:x+w]
    return cropped