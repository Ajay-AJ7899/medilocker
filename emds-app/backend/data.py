from pydantic import BaseModel
from typing import List, Optional

class Patient(BaseModel):
    id: str
    name: str
    age: int
    gender: str
    symptoms: List[str]
    lab_values: dict
    medical_history: List[str]

# Sample data
SAMPLE_PATIENTS = [
    {
        "id": "PAT001",
        "name": "John Doe",
        "age": 45,
        "gender": "Male",
        "symptoms": ["Frequent urination", "Excessive thirst", "Fatigue"],
        "lab_values": {
            "glucose": 140,
            "bmi": 28.5,
            "blood_pressure": 130,
            "insulin": 120,
            "age": 45,
            "family_history": 1  # 1 for Yes, 0 for No
        },
        "medical_history": ["Hypertension"]
    },
    {
        "id": "PAT002",
        "name": "Jane Smith",
        "age": 30,
        "gender": "Female",
        "symptoms": ["Blurred vision", "Slow-healing sores"],
        "lab_values": {
            "glucose": 95,
            "bmi": 22.1,
            "blood_pressure": 110,
            "insulin": 80,
            "age": 30,
            "family_history": 0
        },
        "medical_history": []
    },
    {
        "id": "PAT003",
        "name": "Robert Brown",
        "age": 62,
        "gender": "Male",
        "symptoms": ["Numbness in hands", "Unexplained weight loss"],
        "lab_values": {
            "glucose": 180,
            "bmi": 32.4,
            "blood_pressure": 145,
            "insulin": 160,
            "age": 62,
            "family_history": 1
        },
        "medical_history": ["High Cholesterol", "Obesity"]
    }
]
