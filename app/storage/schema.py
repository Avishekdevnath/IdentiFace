from typing import List, Optional
from dataclasses import dataclass
import numpy as np
from datetime import datetime

@dataclass
class FaceBox:
    x: int
    y: int
    width: int
    height: int

@dataclass
class Person:
    id: str
    name: str
    age: Optional[int] = None
    occupation: Optional[str] = None
    created_at: datetime = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()

@dataclass
class Embedding:
    person_id: str
    vector: List[float]
    pose: Optional[str] = None
    created_at: datetime = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()

@dataclass
class MatchResult:
    person_id: str
    confidence: float
    person: Optional[Person] = None

@dataclass
class RecognitionResult:
    success: bool
    result: Optional[MatchResult] = None
    error: Optional[str] = None
    face_box: Optional[FaceBox] = None
