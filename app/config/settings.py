import os

# Base paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, 'data')
DB_PATH = os.path.join(DATA_DIR, 'embeddings.db')

# Model settings
FACE_DETECTOR = 'mtcnn'
FACE_EMBEDDER = 'facenet'
SIMILARITY_THRESHOLD = 0.8
MAX_FACES = 1

# Phase 4 pose guidance
POSE_STABLE_FRAMES = 6
MIN_FACE_AREA_RATIO = 0.05
AUTO_CAPTURE_FREEZE_MS = 300

# API settings
API_HOST = "127.0.0.1"
API_PORT = 8000

# Debug settings
DEBUG = True
