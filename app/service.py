from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import tempfile
import os
import cv2
from typing import List
from .storage.repository import FaceRecognitionRepository
from .storage.schema import Person, Embedding, RecognitionResult
from .core.recognizer import FaceRecognizer
from .config.settings import API_HOST, API_PORT

app = FastAPI(title="IdentiFace API", description="Offline Face Recognition Module")

# Initialize components
repository = FaceRecognitionRepository()
recognizer = FaceRecognizer(repository)

@app.post("/register")
async def register_person(
    name: str,
    age: int = None,
    occupation: str = None,
    file: UploadFile = File(...)
):
    """
    Register a person with face images.
    """
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as temp_file:
            temp_file.write(await file.read())
            temp_path = temp_file.name

        try:
            # Process the image
            result = recognizer.recognize(temp_path)

            if not result.success:
                raise HTTPException(status_code=400, detail=result.error)

            # For registration, we expect no match (new person)
            if result.result is not None:
                raise HTTPException(status_code=400, detail="Face already registered")

            # Create person
            person_id = name.lower().replace(" ", "_")
            person = Person(id=person_id, name=name, age=age, occupation=occupation)
            repository.save_person(person)

            # Detect and save embedding
            face_boxes = recognizer.detector.detect(temp_path)
            if len(face_boxes) != 1:
                raise HTTPException(status_code=400, detail="Expected exactly one face")

            image = cv2.imread(temp_path)
            face_box = face_boxes[0]
            cropped_face = image[face_box.y:face_box.y+face_box.height,
                                face_box.x:face_box.x+face_box.width]

            embedding_vector = recognizer.embedder.embed(cropped_face)
            embedding = Embedding(person_id=person_id, vector=embedding_vector, pose=None)
            repository.save_embedding(embedding)

            return {"message": f"Registered {name} successfully", "person_id": person_id}

        finally:
            os.unlink(temp_path)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/identify")
async def identify_person(file: UploadFile = File(...)):
    """
    Identify a person from an uploaded image.
    """
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as temp_file:
            temp_file.write(await file.read())
            temp_path = temp_file.name

        try:
            # Recognize
            result = recognizer.recognize(temp_path)

            if not result.success:
                raise HTTPException(status_code=400, detail=result.error)

            if result.result is None:
                return {"identity": "UNKNOWN", "confidence": 0.0}

            return {
                "identity": result.result.person.name if result.result.person else result.result.person_id,
                "person_id": result.result.person_id,
                "confidence": result.result.confidence,
                "profile": {
                    "age": result.result.person.age if result.result.person else None,
                    "occupation": result.result.person.occupation if result.result.person else None
                } if result.result.person else None
            }

        finally:
            os.unlink(temp_path)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/persons")
async def get_persons():
    """
    Get all registered persons.
    """
    try:
        persons = repository.get_all_persons()
        return [
            {
                "id": p.id,
                "name": p.name,
                "age": p.age,
                "occupation": p.occupation,
                "created_at": p.created_at.isoformat()
            }
            for p in persons
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=API_HOST, port=API_PORT)
