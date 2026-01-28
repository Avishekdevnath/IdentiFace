import math
from typing import Optional, Dict, Tuple

import cv2
from facenet_pytorch import MTCNN


class PoseEstimator:
    """
    Lightweight pose estimator using MTCNN keypoints.
    Produces approximate yaw/pitch/roll in degrees for guided enrollment.
    """

    def __init__(self, min_confidence: float = 0.5):
        self.detector = MTCNN(keep_all=True)
        self.min_confidence = min_confidence

    def estimate(self, image) -> Optional[Dict[str, float]]:
        """
        Estimate yaw, pitch, roll from a BGR image.
        Returns dict with yaw, pitch, roll, and face_box.
        """
        if image is None:
            return None

        # MTCNN expects RGB
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        boxes, probs, landmarks = self.detector.detect(rgb, landmarks=True)
        if boxes is None or len(boxes) == 0:
            return None

        # Choose the largest face
        areas = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])
        best_idx = int(areas.argmax())
        if probs is not None and probs[best_idx] < self.min_confidence:
            return None

        if landmarks is None:
            return None

        # landmarks: [left_eye, right_eye, nose, mouth_left, mouth_right]
        lms = landmarks[best_idx]
        left_eye = tuple(lms[0])
        right_eye = tuple(lms[1])
        nose = tuple(lms[2])
        mouth_left = tuple(lms[3])
        mouth_right = tuple(lms[4])

        if not (left_eye and right_eye and nose and mouth_left and mouth_right):
            return None

        lx, ly = left_eye
        rx, ry = right_eye
        nx, ny = nose
        mlx, mly = mouth_left
        mrx, mry = mouth_right

        eye_center_x = (lx + rx) / 2.0
        eye_center_y = (ly + ry) / 2.0
        mouth_center_x = (mlx + mrx) / 2.0
        mouth_center_y = (mly + mry) / 2.0

        inter_eye = math.hypot(rx - lx, ry - ly)
        if inter_eye < 1.0:
            return None

        # Yaw: nose offset from eye center (normalized by half eye distance)
        yaw_raw = (nx - eye_center_x) / (inter_eye / 2.0)
        yaw = max(-45.0, min(45.0, yaw_raw * 30.0))

        # Roll: angle of eye line
        roll = math.degrees(math.atan2(ry - ly, rx - lx))
        roll = max(-45.0, min(45.0, roll))

        # Pitch: nose position between eyes and mouth
        denom = max(1.0, (mouth_center_y - eye_center_y))
        pitch_raw = (ny - eye_center_y) / denom
        pitch = max(-30.0, min(30.0, (pitch_raw - 0.5) * 60.0))

        box = boxes[best_idx]
        x1, y1, x2, y2 = [int(v) for v in box]
        face_box = {
            "x": x1,
            "y": y1,
            "width": max(1, x2 - x1),
            "height": max(1, y2 - y1),
        }

        return {
            "yaw": yaw,
            "pitch": pitch,
            "roll": roll,
            "face_box": face_box,
        }

    @staticmethod
    def is_pose_valid(yaw: float, pitch: float, roll: float, pose_name: str) -> bool:
        # Only enforce the primary axis per pose to reduce false negatives.
        targets = {
            "center": {"yaw": (-18, 18)},
            "left": {"yaw": (-50, -12)},
            "right": {"yaw": (12, 50)},
            "up": {"pitch": (-35, -8)},
            "down": {"pitch": (8, 35)},
            "roll_left": {"roll": (-35, -8)},
            "roll_right": {"roll": (8, 35)},
        }

        if pose_name not in targets:
            return False

        limits = targets[pose_name]
        if "yaw" in limits and not (limits["yaw"][0] <= yaw <= limits["yaw"][1]):
            return False
        if "pitch" in limits and not (limits["pitch"][0] <= pitch <= limits["pitch"][1]):
            return False
        if "roll" in limits and not (limits["roll"][0] <= roll <= limits["roll"][1]):
            return False
        return True

    @staticmethod
    def get_pose_feedback(yaw: float, pitch: float, roll: float, pose_name: str) -> str:
        if pose_name == "center":
            return "Hold straight. Keep head centered."
        if pose_name == "left":
            return "Turn your head slightly left."
        if pose_name == "right":
            return "Turn your head slightly right."
        if pose_name == "up":
            return "Tilt your chin up slightly."
        if pose_name == "down":
            return "Tilt your chin down slightly."
        if pose_name == "roll_left":
            return "Tilt your head left (ear toward shoulder)."
        if pose_name == "roll_right":
            return "Tilt your head right (ear toward shoulder)."
        return "Adjust your head pose."
