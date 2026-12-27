from pydantic import BaseModel


class Patient(BaseModel):
    id: str
    emergency_code: str
    name: str
    age: int
    gender: str
    symptoms: list[str]
    lab_values: dict
    medical_history: list[str]

# Sample data
SAMPLE_PATIENTS = [
    {
        "id": "PAT001",
        "emergency_code": "sample-ogArNQk3uU6QtVmB",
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
        "emergency_code": "sample-ygfY7ZC5QpJh2KWe",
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
        "emergency_code": "sample-wPHK8sTj2RvMz6Ef",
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

# Public fictional card details, ordered by patient ID.
SAMPLE_CARDS = {
    "PAT001": ("Penicillin", "Amlodipine", "Alex Doe · +1 202-555-0142"),
    "PAT002": ("Latex", "Not provided", "Sam Smith · +1 202-555-0153"),
    "PAT003": ("Not provided", "Atorvastatin", "Casey Brown · +1 202-555-0178"),
}
