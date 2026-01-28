import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import argparse
import cv2
from app.storage.repository import FaceRecognitionRepository
from app.storage.schema import Person, Embedding
from app.core.recognizer import FaceRecognizer
from app.core.matcher import FaceMatcher

def register_person(name, images_dir):
    """
    Registers a person by processing images in the directory.
    """
    repository = FaceRecognitionRepository()
    matcher = FaceMatcher(repository)

    # Create person
    person_id = name.lower().replace(" ", "_")
    person = Person(id=person_id, name=name)
    repository.save_person(person)

    embeddings_count = 0

    for image_file in os.listdir(images_dir):
        image_path = os.path.join(images_dir, image_file)
        if not image_file.lower().endswith(('.png', '.jpg', '.jpeg')):
            continue

        try:
            # Detect face and generate embedding
            image = cv2.imread(image_path)
            if image is None:
                print(f"Skipped {image_file}: Could not load image")
                continue

            # Detect faces
            from app.core.detector import FaceDetector
            from app.core.embedder import FaceEmbedder
            detector = FaceDetector()
            embedder = FaceEmbedder()

            face_boxes = detector.detect(image_path)
            if len(face_boxes) != 1:
                print(f"Skipped {image_file}: Expected 1 face, got {len(face_boxes)}")
                continue

            # Crop and embed
            face_box = face_boxes[0]
            cropped = image[face_box.y:face_box.y+face_box.height,
                          face_box.x:face_box.x+face_box.width]
            embedding_vector = embedder.embed(cropped)

            # Save to database
            embedding = Embedding(person_id=person_id, vector=embedding_vector)
            repository.save_embedding(embedding)

            # Add to FAISS index
            matcher.add_embedding(person_id, embedding_vector)

            embeddings_count += 1
            print(f"Processed {image_file} for {name}")

        except Exception as e:
            print(f"Skipped {image_file}: {e}")

    if embeddings_count == 0:
        print(f"No valid images found for {name}")
        repository.delete_person(person_id)  # Clean up
        return

    print(f"Registered {name} with {embeddings_count} embeddings")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Register a person for face recognition")
    parser.add_argument('--name', required=True, help='Name of the person')
    parser.add_argument('--images', required=True, help='Directory containing images of the person')

    args = parser.parse_args()

    if not os.path.exists(args.images):
        print(f"Images directory {args.images} does not exist")
        exit(1)

    register_person(args.name, args.images)