from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import random

from data import SAMPLE_PATIENTS
from model import predict_diabetes, get_shap_explanations

app = FastAPI(title="EMDSS API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Feedback(BaseModel):
    patient_id: str
    doctor_address: str
    status: str # Approved/Rejected
    comments: Optional[str] = None

class ChatRequest(BaseModel):
    patient_id: str
    message: str

class PredictionInput(BaseModel):
    pregnancies: float
    glucose: float
    blood_pressure: float
    skin_thickness: float
    insulin: float
    bmi: float
    diabetes_pedigree: float
    age: float

# In-memory feedback storage for demo
FEEDBACK_HISTORY = []

@app.get("/")
async def root():
    return {"message": "EMDSS API is running"}

@app.get("/patients/{patient_id}")
async def get_patient(patient_id: str):
    patient = next((p for p in SAMPLE_PATIENTS if p["id"] == patient_id), None)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient

@app.get("/predict/{patient_id}")
async def get_prediction(patient_id: str):
    patient = next((p for p in SAMPLE_PATIENTS if p["id"] == patient_id), None)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    prediction = predict_diabetes(patient["lab_values"])
    explanation = get_shap_explanations(patient["lab_values"])
    
    return {
        "patient_id": patient_id,
        "prediction": prediction,
        "explanation": explanation,
        "recommendations": {
            "lifestyle": [
                "Reduce carbohydrate intake",
                "30 minutes of daily aerobic exercise",
                "Maintain consistent sleep schedule"
            ],
            "medication": "Metformin 500mg (consult physician first)" if prediction["risk_level"] == "High" else "Monitor glucose levels weekly",
            "monitoring": "Every 2 weeks" if prediction["risk_level"] == "High" else "Monthly"
        },
        "references": [
            {"title": "ADA Standards of Medical Care in Diabetes 2024", "url": "https://diabetesjournals.org/"},
            {"title": "WHO Guidelines on Diabetes Management", "url": "https://www.who.int/"}
        ]
    }

@app.post("/feedback")
async def submit_feedback(feedback: Feedback):
    FEEDBACK_HISTORY.append(feedback.dict())
    return {"status": "success", "message": "Feedback submitted"}

@app.post("/chat")
async def ai_chatbot(request: ChatRequest):
    patient = next((p for p in SAMPLE_PATIENTS if p["id"] == request.patient_id), None)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient context not found")
    
    prediction = predict_diabetes(patient["lab_values"])
    msg = request.message.lower()
    
    if "why" in msg or "prediction" in msg:
        response = f"Diabetes was predicted with {prediction['probability']}% confidence because of high glucose levels ({patient['lab_values']['glucose']}) and BMI ({patient['lab_values']['bmi']})."
    elif "lab" in msg or "value" in msg:
        response = f"The key lab values used were Glucose: {patient['lab_values']['glucose']}, BMI: {patient['lab_values']['bmi']}, and Insulin: {patient['lab_values']['insulin']}."
    else:
        response = "I am the EMDSS Assistant. I can help explain this patient's risk profile based on their clinical data. Ask me about the prediction or lab values."
        
    return {"response": response}

@app.post("/predict-manual")
async def get_manual_prediction(input_data: PredictionInput):
    # Map the input data to the format expected by the model
    features = {
        "glucose": input_data.glucose,
        "bmi": input_data.bmi,
        "age": input_data.age,
        "family_history": 1 if input_data.diabetes_pedigree > 0.5 else 0, # Simplified mapping
        "pregnancies": input_data.pregnancies,
        "blood_pressure": input_data.blood_pressure,
        "skin_thickness": input_data.skin_thickness,
        "insulin": input_data.insulin
    }
    
    prediction = predict_diabetes(features)
    explanation = get_shap_explanations(features)
    
    return {
        "prediction": prediction,
        "explanation": explanation,
        "recommendations": {
            "lifestyle": [
                "Reduce carbohydrate intake",
                "30 minutes of daily aerobic exercise",
                "Maintain consistent sleep schedule"
            ],
            "medication": "Metformin 500mg (consult physician first)" if prediction["risk_level"] == "High" else "Monitor glucose levels weekly",
            "monitoring": "Every 2 weeks" if prediction["risk_level"] == "High" else "Monthly"
        },
        "references": [
            {"title": "ADA Standards of Medical Care in Diabetes 2024", "url": "https://diabetesjournals.org/"},
            {"title": "WHO Guidelines on Diabetes Management", "url": "https://www.who.int/"}
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
