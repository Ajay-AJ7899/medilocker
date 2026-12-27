# MediLocker

**One place for medical records. One QR code for each patient.**

When a patient arrives unconscious, a doctor may have no way to ask about allergies, current medications or past conditions. MediLocker aims to save time during the **golden hour** by making essential information available with a single scan, even when the patient cannot unlock a phone or sign in.

[Emergency access](#emergency-access) · [MetaMask login](#metamask-login) · [Run locally](#run-on-windows) · [Phone testing](#test-a-qr-code-on-a-phone) · [API](#api)

> **Demo only.** Use fictional records and a test wallet. The information is unverified. Do not use this app for medical care or real patient data.

## Emergency access

The goal is to keep a patient's prescriptions, lab reports, discharge summaries and medical history together. The current demo supports private text notes and a separate emergency summary. Document uploads and hospital integrations are future work.

| Patient's QR card | What anyone scanning it sees |
| --- | --- |
| ![Emergency QR options for John Doe with preview, copy, download and print controls](docs/screenshots/emergency-qr.png) | ![Read-only emergency summary with name, allergies, medications, conditions and emergency contact](docs/screenshots/emergency-summary.png) |

1. **Before an emergency**, the patient chooses which details to include. They can print a wallet card or save the QR image on a phone.
2. **At the scene**, a doctor, paramedic or bystander scans the unique code with a phone camera. Anyone with the link can open the read-only summary without a wallet, account or patient approval at that moment.
3. **After a change**, the patient can update the summary without replacing the printed code. If a card is lost, they can revoke the link and issue a new one. Revocation cannot erase copies someone already saved.

**Try it without MetaMask.** [Start the app](#run-on-windows), select one of the three fictional patients and choose **Emergency QR**. Use **Preview** to see the reader's view, **Copy link** to share the URL, **Save PNG** to download the code or **Print** to make a card. Each sample has a distinct, fixed code. The screenshot above points to the local demo. [Phone testing](#test-a-qr-code-on-a-phone) requires a reachable server.

## MetaMask login

Sign in to manage your own fictional profile. The public sample dashboard remains available to everyone.

1. Open the app on localhost or HTTPS with the MetaMask browser extension enabled. Choose **MetaMask login** and **Sign in with MetaMask**.
2. Select a test account and review the one-time login message. The backend checks the signature before opening a session. The app requests no payment, transaction, seed phrase or private key.
3. In **My locker**, enter a display name and any emergency details you want to share. Put other information in **Private record notes**. Leave sharing unchecked to keep everything private.
4. To publish, check **Share the fields above** and select **Save locker → Emergency QR**. Only the five summary fields appear on the card. The wallet address and private notes stay out of the public response.
5. To revoke the link, uncheck sharing and save. Re-enable sharing and save again to get a new code. Use **Sign out** to end the session. Signing out leaves a published card available.

<details>
<summary>View the MetaMask login and locker screens</summary>

| Sign in | Manage sharing |
| --- | --- |
| ![Sign-in prompt for the MetaMask browser extension](docs/screenshots/metamask-login.png) | ![Fictional profile with sharing enabled and private notes below the sharing control](docs/screenshots/my-locker.png) |

</details>

### Storage and access

Each wallet has one locker. The server stores it in an **unencrypted local SQLite file** at `backend/locker.sqlite3`. Anyone with file access could read the data. No records are written to a blockchain. The QR contains a link with a random identifier. Anyone who copies that link can see the shared fields while the link is active.

The demo uses [Sign-In with Ethereum](https://eips.ethereum.org/EIPS/eip-4361) messages and [MetaMask message signing](https://docs.metamask.com/metamask-connect/evm/guides/sign-data/siwe/). A signature proves control of a signing account. It does not verify a patient's identity or a doctor's credentials. Only standard externally owned accounts are supported. Challenges expire after five minutes and sessions after one hour. Sessions and feedback reset on server restart. Saved lockers and published links persist.

## Feature walkthrough

Select a sample patient to see lab values, symptoms, history and a simulated diabetes score together.

![MediLocker dashboard showing John Doe’s sample record, a simulated score of 58.66%, the four score factors and lab values](docs/screenshots/dashboard.png)

The score comes from a hand-written formula. The factor chart, summaries and recommendations are illustrative. The assistant uses keyword matching.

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

Use Python 3.12 and Node.js 22.12+ with npm. SQLite is included with Python. No separate database service or blockchain API key is required. If upgrading from the earlier dashboard, rerun the dependency and build steps.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe backend/main.py
```

On macOS or Linux, use `python3.12` in place of `py -3.12`, `.venv/bin/python` for the virtual environment interpreter and `npm` in place of `npm.cmd`.

### Test a QR code on a phone

A phone interprets `127.0.0.1` and `localhost` as the phone itself. For a cross-device test, use a trusted private Wi-Fi network and fictional sample data only. Keep the local server running. In a second PowerShell window, replace the example IP with the computer's private Wi-Fi IPv4 address from `ipconfig`.

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 192.168.1.25 --port 8001
```

Open `http://192.168.1.25:8001` on the computer, select a sample patient and generate the code there. Check that the phone can reach that address, then scan the code. This serves the demo over plain HTTP to devices that can reach the address. Stop the second server with Ctrl+C when done. Do not expose the demo to the public internet.

For a wallet-managed card, keep signing in on localhost. In [development](#development), set `$env:VITE_EMERGENCY_ORIGIN = "http://192.168.1.25:8001"` before starting Vite. Use the address of your own second server pointing to the same SQLite file. This setting changes the destination of every QR link. The receiving server must be online when someone scans.

## Project layout

| Path | Purpose |
| --- | --- |
| `backend/main.py` | FastAPI routes, in-memory feedback and serving the built React app |
| `backend/locker.py` | Wallet authentication, SQLite storage and read-only QR summaries |
| `backend/data.py` | Fictional patient records and response schema |
| `backend/model.py` | Demo scoring formula and illustrative factor values |
| `backend/requirements.txt` | Python dependencies |
| `frontend/src/` | React dashboard, forms, styles and API requests |
| `frontend/vite.config.js` | Vite development proxy |
| `docs/screenshots/` | Desktop and mobile screenshots for this guide |
| `tests/test_app.py` | Smoke tests against the running app |
| `tests/test_locker.py` | Private notes, sharing and revocation tests using a temporary database |

Git ignores the SQLite database and the generated `.venv/`, `frontend/node_modules/` and `frontend/dist/` directories.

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
| POST | `/api/emergency` | Read a shared summary using the code from a QR link |
| POST | `/api/auth/challenge`, `/api/auth/verify` | Request a one-time message and verify its signature |
| GET | `/api/auth/session` | Check the current wallet session |
| POST | `/api/auth/logout` | End the session |
| GET, POST | `/api/locker` | Read or save the signed-in wallet's profile, sharing choice and notes |
| GET | `/api/patients` | List sample records |
| GET | `/api/patients/PAT001` | Fetch one record |
| GET | `/api/predict/PAT001` | Get a simulated score and explanation |
| POST | `/api/predict-manual` | Score the eight manual form fields |
| POST | `/api/chat` | Ask about the selected patient's score or lab values |
| POST | `/api/feedback` | Record a review in memory |

See [the API docs](http://127.0.0.1:8000/docs) for request bodies and response formats. The original patient, prediction, chat and feedback routes also work without the `/api` prefix.

The manual form keeps the original eight inputs for compatibility. Only glucose, BMI, age and the family history flag affect the score. The demo sets that flag when the diabetes pedigree input exceeds 0.5.
