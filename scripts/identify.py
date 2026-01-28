import argparse
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.storage.repository import FaceRecognitionRepository
from app.core.recognizer import FaceRecognizer

def identify_person(image_path):
    """
    Identifies the person in the image.
    """
    repository = FaceRecognitionRepository()
    recognizer = FaceRecognizer(repository)

    result = recognizer.recognize(image_path)

    if not result.success:
        print(f"Error: {result.error}")
        return

    if result.result is None:
        print("IDENTITY: UNKNOWN")
        print("CONFIDENCE: 0.00")
        return

    print(f"IDENTITY: {result.result.person.name if result.result.person else result.result.person_id}")
    print(f"CONFIDENCE: {result.result.confidence:.2f}")

    if result.result.person:
        profile = {
            "age": result.result.person.age,
            "occupation": result.result.person.occupation
        }
        print(f"PROFILE: {profile}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Identify a person from an image")
    parser.add_argument('--image', required=True, help='Path to the image file')

    args = parser.parse_args()

    if not os.path.exists(args.image):
        print(f"Image file {args.image} does not exist")
        exit(1)

    identify_person(args.image)