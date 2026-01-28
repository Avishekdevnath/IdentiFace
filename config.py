import os

# Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Data directories
DATA_DIR = os.path.join(BASE_DIR, 'data')
REGISTERED_DIR = os.path.join(DATA_DIR, 'registered')
UNKNOWN_DIR = os.path.join(DATA_DIR, 'unknown')

# Models directories
MODELS_DIR = os.path.join(BASE_DIR, 'models')
DETECTOR_DIR = os.path.join(MODELS_DIR, 'detector')
EMBEDDER_DIR = os.path.join(MODELS_DIR, 'embedder')

# Core directories
CORE_DIR = os.path.join(BASE_DIR, 'core')
SCRIPTS_DIR = os.path.join(BASE_DIR, 'scripts')
UTILS_DIR = os.path.join(BASE_DIR, 'utils')

# Configuration
SIMILARITY_THRESHOLD = 0.8
FACE_DETECTOR = 'mtcnn'  # Options: 'mtcnn', 'opencv_dnn'
FACE_EMBEDDER = 'facenet'  # Options: 'insightface', 'facenet'

# Model paths (to be set after download)
DETECTOR_MODEL_PATH = None  # For OpenCV DNN if used
EMBEDDER_MODEL_PATH = None  # For InsightFace or FaceNet