# MediLocker

MediLocker is a local demo for exploring three fictional patient records. Select a patient to see their lab values, symptoms, history and simulated diabetes score together.

[Run on Windows](#run-on-windows) · [First-time setup](#first-time-setup) · [Development](#development) · [API](#api)

![MediLocker dashboard showing John Doe’s sample record, a simulated score of 58.66%, the four score factors and lab values](docs/screenshots/dashboard.png)

**Use fictional data only.** The score comes from a hand-written formula. The factor chart, summaries and recommendations are illustrative. The assistant uses keyword matching. Nothing here is validated for diagnosis or treatment. The demo has no authentication or database, and feedback disappears when the server stops.

## Feature walkthrough

| Find a patient | Ask about the score |
| --- | --- |
| Search by name or ID. Select `PAT002` to open Jane Smith’s sample record. | Choose **Ask assistant** and enter “What affects the score?” to see which values the formula uses. |
| ![Patient search filtered to PAT002 with Jane Smith selected](docs/screenshots/patient-search.png) | ![Assistant explaining Jane Smith’s simulated score of 33.29%](docs/screenshots/assistant.png) |

| Try a manual assessment | Submit feedback |
| --- | --- |
| Open **Manual assessment** and enter the example values below to reproduce the dashboard score of 58.66%. | Select **Feedback** on a record, enter a reviewer ID, choose Approved or Rejected and optionally add a comment. |
| ![Completed manual assessment showing all eight inputs and the calculated score](docs/screenshots/manual-assessment.png) | ![Approved review for John Doe with a comment and submission confirmation](docs/screenshots/feedback.png) |

<details>
<summary>View the mobile dashboard</summary>

On narrow screens the patient list, score, factors and lab values stack vertically.

<img src="docs/screenshots/mobile.png" width="390" alt="Mobile layout showing Robert Brown’s sample record with the score above the factor chart and lab values">

</details>

## Run on Windows

Open PowerShell in the `medilocer` folder. If the environment and frontend build are already present, start the app with one command.

```powershell
.\.venv\Scripts\python.exe backend/main.py
```

Open [MediLocker](http://127.0.0.1:8000/) or [interactive API docs](http://127.0.0.1:8000/docs). Press Ctrl+C in the server terminal to stop it.

### First-time setup

Use Python 3.12 and Node.js 22.12+ with npm. This project was tested with Python 3.12 and Node.js 24. No database, API key or environment file is required.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe backend/main.py
```

On macOS or Linux, use `python3.12` in place of `py -3.12`, `.venv/bin/python` for the virtual environment interpreter and `npm` in place of `npm.cmd`.

## Project layout

| Path | Purpose |
| --- | --- |
| `backend/main.py` | FastAPI routes, in-memory feedback and serving the built React app |
| `backend/data.py` | Fictional patient records and response schema |
| `backend/model.py` | Demo scoring formula and illustrative factor values |
| `backend/requirements.txt` | Python dependencies |
| `frontend/src/` | React dashboard, forms, styles and API requests |
| `frontend/vite.config.js` | Vite development proxy |
| `docs/screenshots/` | Desktop and mobile screenshots for this guide |
| `tests/test_app.py` | Smoke tests against the running app |

Git ignores the generated `.venv/`, `frontend/node_modules/` and `frontend/dist/` directories.

## Development

Start the API with automatic reload in one terminal. Stop any existing server on port 8000 first.

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --reload-dir backend
```

Start Vite in another terminal at the repository root.

```powershell
npm.cmd --prefix frontend run dev
```

Open the URL Vite prints, usually [localhost:5173](http://localhost:5173/). Vite forwards API and documentation requests to port 8000. For the combined server, rebuild the frontend after editing it and restart Python. If the home page shows a JSON message, run the build step and restart the server.

## Checks

With the combined server running on port 8000, run these commands in a second terminal.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip check
npm.cmd --prefix frontend run lint
```

For a quick manual check, select `PAT001`. The demo should display John Doe and a score of 58.66%. Select `PAT003` to see the record and score change.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/` | Health check |
| GET | `/api/patients` | List sample records |
| GET | `/api/patients/PAT001` | Fetch one record |
| GET | `/api/predict/PAT001` | Get a simulated score and explanation |
| POST | `/api/predict-manual` | Score the eight manual form fields |
| POST | `/api/chat` | Ask about the selected patient's score or lab values |
| POST | `/api/feedback` | Record a review in memory |

See [the API docs](http://127.0.0.1:8000/docs) for request bodies and response formats. The original patient, prediction, chat and feedback routes also work without the `/api` prefix.

The manual form keeps the original eight inputs for compatibility. Only glucose, BMI, age and the family history flag affect the score. The demo sets that flag when the diabetes pedigree input exceeds 0.5.
