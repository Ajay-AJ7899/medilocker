"""Smoke tests for the local, built app running on port 8000."""
import json
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen


BASE_URL = "http://127.0.0.1:8000"


def api(path, payload=None):
    body = json.dumps(payload).encode() if payload is not None else None
    request = Request(BASE_URL + "/api" + path, body, {"Content-Type": "application/json"})
    with urlopen(request, timeout=5) as response:
        return json.load(response)


class AppTests(unittest.TestCase):
    def test_frontend(self):
        with urlopen(BASE_URL, timeout=5) as response:
            self.assertIn(b'<div id="root">', response.read())

    def test_sample_assessments(self):
        patients = api("/patients")
        self.assertTrue(patients)
        for patient in patients:
            patient_id = patient["id"]
            with self.subTest(patient_id=patient_id):
                self.assertEqual(api("/patients/" + patient_id), patient)
                result = api("/predict/" + patient_id)
                values = patient["lab_values"].copy()
                values["diabetes_pedigree"] = values.pop("family_history")
                manual = api("/predict-manual", dict(values, skin_thickness=0, pregnancies=0))
                self.assertEqual(result["prediction"], manual["prediction"])
                self.assertEqual(result["explanation"], manual["explanation"])
                chat = api("/chat", {"patient_id": patient_id, "message": "lab values"})
                self.assertIn(str(values["glucose"]), chat["response"])

    def test_unknown_patient(self):
        with self.assertRaises(HTTPError) as error:
            api("/patients/unknown")
        self.assertEqual(error.exception.code, 404)

    def test_incomplete_form(self):
        with self.assertRaises(HTTPError) as error:
            api("/predict-manual", {})
        self.assertEqual(error.exception.code, 422)
