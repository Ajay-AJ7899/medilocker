from pathlib import Path

from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

if __package__:
    from .locker import router as locker
    from .data import SAMPLE_PATIENTS, Patient
    from .model import get_shap_explanations, predict_diabetes
else:
    from locker import router as locker
    from data import SAMPLE_PATIENTS, Patient
    from model import get_shap_explanations, predict_diabetes

app = FastAPI(title="MediLocker demo API")
app.include_router(locker, prefix="/api")
api = APIRouter()
FEEDBACK_HISTORY = []


class Feedback(BaseModel):
    patient_id: str
    doctor_address: str
    status: str
    comments: str | None = None


class ChatRequest(BaseModel):
    patient_id: str
    message: str


class PredictionInput(BaseModel, allow_inf_nan=False):
    pregnancies: float
    glucose: float
    blood_pressure: float
    skin_thickness: float
    insulin: float
    bmi: float
    diabetes_pedigree: float
    age: float


def assessment(features):
    prediction = predict_diabetes(features)
    return {
        "prediction": prediction,
        "explanation": get_shap_explanations(features),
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


@api.get("/")
def health():
    return {"message": "MediLocker API is running"}


@api.get("/patients", response_model=list[Patient])
def list_patients():
    return SAMPLE_PATIENTS


@api.get("/patients/{patient_id}", response_model=Patient)
def get_patient(patient_id: str):
    for patient in SAMPLE_PATIENTS:
        if patient["id"] == patient_id:
            return patient
    raise HTTPException(status_code=404, detail="Patient not found")


@api.get("/predict/{patient_id}")
def get_prediction(patient_id: str):
    patient = get_patient(patient_id)
    return {"patient_id": patient_id, **assessment(patient["lab_values"])}


@api.post("/predict-manual")
def get_manual_prediction(input_data: PredictionInput):
    features = input_data.model_dump()
    features["family_history"] = int(features.pop("diabetes_pedigree") > 0.5)
    return assessment(features)


@api.post("/feedback")
def submit_feedback(feedback: Feedback):
    get_patient(feedback.patient_id)
    FEEDBACK_HISTORY.append(feedback.model_dump())
    return {"status": "success", "message": "Feedback submitted"}


@api.post("/chat")
def ai_chatbot(request: ChatRequest):
    labs = get_patient(request.patient_id)["lab_values"]
    msg = request.message.lower()
    if "why" in msg or "predict" in msg or "score" in msg:
        prediction = predict_diabetes(labs)
        response = (
            f"The simulated score is {prediction['probability']}%. "
            f"The formula uses glucose ({labs['glucose']}), BMI ({labs['bmi']}), "
            f"age ({labs['age']}) and family history."
        )
    elif "lab" in msg or "value" in msg:
        response = (
            f"Glucose is {labs['glucose']}, BMI is {labs['bmi']} "
            f"and insulin is {labs['insulin']}."
        )
    else:
        response = "Ask about the simulated prediction or the sample lab values."
    return {"response": response}


app.include_router(api, prefix="/api")
dist = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if (dist / "index.html").is_file():
    app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(dist / "index.html")


# Keep the original API paths available to existing clients.
app.include_router(api, include_in_schema=False)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
