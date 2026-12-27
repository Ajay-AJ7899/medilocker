"""Smoke tests for the local, built app running on port 8000."""
import json
import secrets
import unittest
from http.cookiejar import CookieJar
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, Request, build_opener, urlopen

from eth_keys import keys


BASE_URL = "http://127.0.0.1:8000"


def api(path, payload=None, opener=urlopen):
    body = json.dumps(payload).encode() if payload is not None else None
    headers = {"Content-Type": "application/json", "Origin": BASE_URL}
    request = Request(BASE_URL + "/api" + path, body, headers)
    with opener(request, timeout=5) as response:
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

    def test_public_cards(self):
        patients = api("/patients")
        self.assertEqual(len(patients), len({p["emergency_code"] for p in patients}))
        for patient in patients:
            card = api("/emergency", {"code": patient["emergency_code"]})
            self.assertEqual(card["name"], patient["name"])
            self.assertEqual(set(card), {"name", "allergies", "medications", "conditions", "contact"})
        with self.assertRaises(HTTPError) as error:
            api("/emergency", {"code": "unknown"})
        self.assertEqual(error.exception.code, 404)

    def test_login_and_logout(self):
        browser = build_opener(HTTPCookieProcessor(CookieJar()))
        key = keys.PrivateKey(secrets.token_bytes(32))
        address = key.public_key.to_checksum_address()

        def call(path, data=None):
            return api(path, data, browser.open)

        with self.assertRaises(HTTPError) as error:
            call("/locker")
        self.assertEqual(error.exception.code, 401)
        login = {"address": address, "chain_id": 1}
        message = call("/auth/challenge", login)["message"].encode()
        signature = key.sign_msg(b"\x19Ethereum Signed Message:\n" + str(len(message)).encode() + message)
        proof = {"signature": signature.to_hex()}
        self.assertEqual(call("/auth/verify", proof)["address"], address)
        self.assertEqual(call("/locker")["address"], address)
        with self.assertRaises(HTTPError) as error:
            call("/auth/verify", proof)
        self.assertEqual(error.exception.code, 401)
        call("/auth/logout", {})
        self.assertIsNone(call("/auth/session")["address"])
        call("/auth/challenge", login)
        with self.assertRaises(HTTPError) as error:
            call("/auth/verify", proof)
        self.assertEqual(error.exception.code, 401)

    def test_incomplete_form(self):
        with self.assertRaises(HTTPError) as error:
            api("/predict-manual", {})
        self.assertEqual(error.exception.code, 422)
