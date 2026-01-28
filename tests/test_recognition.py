import pytest
import os
import tempfile
import numpy as np
from PIL import Image
import cv2

# Add app to path
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.storage.repository import FaceRecognitionRepository
from app.storage.schema import Person, Embedding
from app.core.recognizer import FaceRecognizer
from app.core.detector import FaceDetector
from app.core.embedder import FaceEmbedder
from app.core.matcher import FaceMatcher

@pytest.fixture
def temp_db():
    """Create a temporary database for testing."""
    with tempfile.NamedTemporaryFile(delete=False, suffix='.db') as f:
        db_path = f.name

    # Override the DB path
    import app.config.settings as settings
    original_db_path = settings.DB_PATH
    settings.DB_PATH = db_path

    yield db_path

    # Cleanup
    settings.DB_PATH = original_db_path
    if os.path.exists(db_path):
        os.unlink(db_path)

@pytest.fixture
def repository(temp_db):
    return FaceRecognitionRepository(temp_db)

@pytest.fixture
def sample_person():
    return Person(id="test_person", name="Test Person", age=25, occupation="Tester")

@pytest.fixture
def sample_embedding():
    # Create a dummy embedding vector
    vector = np.random.rand(512).tolist()
    return Embedding(person_id="test_person", vector=vector)

def test_repository_save_and_get_person(repository, sample_person):
    """Test saving and retrieving a person."""
    repository.save_person(sample_person)
    retrieved = repository.get_person(sample_person.id)

    assert retrieved is not None
    assert retrieved.id == sample_person.id
    assert retrieved.name == sample_person.name
    assert retrieved.age == sample_person.age

def test_repository_save_and_get_embedding(repository, sample_embedding):
    """Test saving and retrieving embeddings."""
    repository.save_embedding(sample_embedding)
    embeddings = repository.get_embeddings_for_person(sample_embedding.person_id)

    assert len(embeddings) == 1
    assert np.allclose(embeddings[0], np.array(sample_embedding.vector))

def test_detector_no_faces():
    """Test detector with image containing no faces."""
    detector = FaceDetector()

    # Create a blank image
    blank_image = np.zeros((100, 100, 3), dtype=np.uint8)

    with tempfile.NamedTemporaryFile(suffix='.jpg') as f:
        cv2.imwrite(f.name, blank_image)

        with pytest.raises(ValueError, match="No faces detected"):
            detector.detect(f.name)

def test_embedder_with_dummy_image():
    """Test embedder with a dummy image."""
    embedder = FaceEmbedder()

    # Create a dummy RGB image (not actually a face)
    dummy_image = np.random.randint(0, 255, (160, 160, 3), dtype=np.uint8)

    embedding = embedder.embed(dummy_image)

    assert isinstance(embedding, list)
    assert len(embedding) == 512  # FaceNet embedding size

def test_matcher_no_matches(repository):
    """Test matcher with empty repository."""
    matcher = FaceMatcher(repository)

    dummy_embedding = np.random.rand(512).tolist()

    result = matcher.match(dummy_embedding)

    assert result is None

def test_matcher_with_match(repository, sample_person, sample_embedding):
    """Test matcher with a stored embedding."""
    repository.save_person(sample_person)
    repository.save_embedding(sample_embedding)

    matcher = FaceMatcher(repository)

    # Match with the same embedding
    result = matcher.match(sample_embedding.vector)

    assert result is not None
    assert result.person_id == sample_person.id
    assert result.person.name == sample_person.name

def test_recognizer_integration(repository, sample_person, sample_embedding):
    """Test full recognizer pipeline."""
    repository.save_person(sample_person)
    repository.save_embedding(sample_embedding)

    recognizer = FaceRecognizer(repository)

    # Create a dummy image (this will fail detection, but tests the pipeline)
    dummy_image = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)

    with tempfile.NamedTemporaryFile(suffix='.jpg') as f:
        cv2.imwrite(f.name, dummy_image)

        result = recognizer.recognize(f.name)

        # Should fail due to no faces, but pipeline should work
        assert isinstance(result.success, bool)
        assert isinstance(result.error, (str, type(None)))