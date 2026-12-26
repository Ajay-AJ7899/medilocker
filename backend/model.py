def predict_diabetes(features):
    """
    Simulates a disease prediction model.
    In a real scenario, this would use a pre-trained scikit-learn or XGBoost model.
    """
    glucose = features.get('glucose', 100)
    bmi = features.get('bmi', 25)
    age = features.get('age', 30)
    family_history = features.get('family_history', 0)
    
    # Simple heuristic-based prediction for demo
    score = (glucose - 100) * 0.01 + (bmi - 25) * 0.05 + (age - 30) * 0.005 + (family_history * 0.2)
    probability = 1 / (1 + pow(2.718, min(700, 0.5 - score)))
    
    disease = "Diabetes" if probability > 0.5 else "No Diabetes"
    confidence = round(probability * 100, 2)
    
    return {
        "prediction": disease,
        "probability": confidence,
        "risk_level": "High" if probability > 0.7 else "Moderate" if probability > 0.3 else "Low"
    }

def get_shap_explanations(features):
    """
    Simulates SHAP values for the features.
    Positive values increase the risk, negative values decrease it.
    """
    glucose = features.get('glucose', 100)
    bmi = features.get('bmi', 25)
    age = features.get('age', 30)
    family_history = features.get('family_history', 0)
    
    explanations = [
        {"feature": "Glucose Level", "value": round((glucose - 100) * 0.04, 2)},
        {"feature": "BMI", "value": round((bmi - 25) * 0.15, 2)},
        {"feature": "Age", "value": round((age - 40) * 0.02, 2)},
        {"feature": "Family History", "value": 0.45 if family_history == 1 else -0.2}
    ]
    
    # Sort by absolute impact
    explanations.sort(key=lambda x: abs(x['value']), reverse=True)
    
    summary = ""
    if glucose > 120:
        summary += f"Glucose ({glucose:g} mg/dL) increases the simulated score. "
    if bmi > 30:
        summary += f"BMI ({bmi:g}) increases the simulated score. "
    if family_history:
        summary += "The family history flag is set. "
    
    if not summary:
        summary = "No additional flags in the demo formula."
        
    return {
        "impacts": explanations,
        "summary": summary.strip()
    }
