"""Wallet sign-in and local SQLite storage for fictional demo records."""
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
import secrets
import sqlite3
from threading import Lock

from cachetools import TTLCache
from eth_keys import keys
from eth_keys.exceptions import BadSignature, ValidationError
from eth_utils import to_checksum_address
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field

if __package__:
    from .data import SAMPLE_CARDS, SAMPLE_PATIENTS
else:
    from data import SAMPLE_CARDS, SAMPLE_PATIENTS

DB = Path(__file__).with_name("locker.sqlite3")
CHALLENGE_TTL = 300
SESSION_TTL = 3600
challenges = TTLCache(maxsize=1024, ttl=CHALLENGE_TTL)
sessions = TTLCache(maxsize=1024, ttl=SESSION_TTL)
lock = Lock()


def private_response(response: Response):
    response.headers["Cache-Control"] = "no-store"


router = APIRouter(dependencies=[Depends(private_response)])


def origin(request: Request):
    base = f"{request.url.scheme}://{request.url.netloc}"
    if request.headers.get("origin") != base:
        raise HTTPException(403, "Use the same origin for login and locker updates.")
    if request.url.scheme != "https" and request.url.hostname not in ("localhost", "127.0.0.1", "::1"):
        raise HTTPException(403, "Use localhost or HTTPS for wallet access.")
    return base


def set_cookie(response, name, value, base, age):
    response.set_cookie(name, value, max_age=age, path="/api", httponly=True,
                        samesite="strict", secure=base.startswith("https://"))


class Login(BaseModel):
    address: str = Field(pattern=r"^0x[0-9a-fA-F]{40}$")
    chain_id: int = Field(gt=0, le=2**53 - 1)


class Proof(BaseModel):
    signature: str = Field(pattern=r"^0x[0-9a-fA-F]{130}$")


@router.post("/auth/challenge")
def challenge(data: Login, request: Request, response: Response, base: str = Depends(origin)):
    address = to_checksum_address(data.address)
    now = datetime.now(timezone.utc).replace(microsecond=0)
    expires = now + timedelta(seconds=CHALLENGE_TTL)
    message = (
        f"{request.url.netloc} wants you to sign in with your Ethereum account:\n"
        f"{address}\n\nSign in to the MediLocker demo. No transaction is requested.\n\n"
        f"URI: {base}/\nVersion: 1\nChain ID: {data.chain_id}\n"
        f"Nonce: {secrets.token_hex(16)}\nIssued At: {now.isoformat()}\n"
        f"Expiration Time: {expires.isoformat()}"
    )
    key = secrets.token_urlsafe(32)
    with lock:
        challenges.pop(request.cookies.get("ml_challenge"), None)
        challenges[key] = (base, address, message)
    set_cookie(response, "ml_challenge", key, base, CHALLENGE_TTL)
    return {"message": message}


def signed_by(message: str, signature: str) -> str:
    # MetaMask personal_sign uses the EIP-191 byte prefix and v = 27 or 28.
    raw = bytes.fromhex(signature[2:])
    v = raw[-1]
    if v in (27, 28):
        v -= 27
    data = message.encode()
    payload = b"\x19Ethereum Signed Message:\n" + str(len(data)).encode() + data
    proof = keys.Signature(raw[:-1] + bytes([v]))
    return proof.recover_public_key_from_msg(payload).to_checksum_address()


@router.post("/auth/verify")
def verify(data: Proof, request: Request, response: Response, base: str = Depends(origin)):
    with lock:
        entry = challenges.pop(request.cookies.get("ml_challenge"), None)
    if not entry or entry[0] != base:
        raise HTTPException(401, "Sign-in expired. Please try again.")
    _, address, message = entry
    try:
        signer = signed_by(message, data.signature)
    except (BadSignature, ValidationError, ValueError):
        signer = None
    if signer != address:
        raise HTTPException(401, "The signature did not match this account.")
    key = secrets.token_urlsafe(32)
    with lock:
        sessions.pop(request.cookies.get("ml_session"), None)
        sessions[key] = (base, address)
    response.delete_cookie("ml_challenge", path="/api")
    set_cookie(response, "ml_session", key, base, SESSION_TTL)
    return {"address": address}


@router.get("/auth/session")
def session(request: Request):
    with lock:
        entry = sessions.get(request.cookies.get("ml_session"))
    base = f"{request.url.scheme}://{request.url.netloc}"
    return {"address": entry[1] if entry and entry[0] == base else None}


@router.post("/auth/logout", dependencies=[Depends(origin)])
def logout(request: Request, response: Response):
    with lock:
        challenges.pop(request.cookies.get("ml_challenge"), None)
        sessions.pop(request.cookies.get("ml_session"), None)
    for name in ("ml_session", "ml_challenge"):
        response.delete_cookie(name, path="/api")
    return {"address": None}


def owner(request: Request):
    address = session(request)["address"]
    if not address:
        raise HTTPException(401, "Sign in again to access your locker.")
    return address


class Summary(BaseModel, str_strip_whitespace=True):
    name: str = Field(min_length=1, max_length=100)
    allergies: str = Field(default="", max_length=300)
    medications: str = Field(default="", max_length=300)
    conditions: str = Field(default="", max_length=300)
    contact: str = Field(default="", max_length=150)


class Record(BaseModel):
    address: str
    summary: Summary
    notes: str = Field(default="", max_length=10000)
    publish: bool = False


def database():
    # Each request owns its connection, but FastAPI can switch worker threads.
    with closing(sqlite3.connect(DB, check_same_thread=False)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE IF NOT EXISTS lockers (
            address TEXT PRIMARY KEY, summary TEXT NOT NULL,
            notes TEXT NOT NULL, code TEXT UNIQUE
        )""")
        yield db


@router.get("/locker")
def read_locker(address: str = Depends(owner), db=Depends(database)):
    row = db.execute("SELECT * FROM lockers WHERE address = ?", (address,)).fetchone()
    if row is None:
        return {"address": address, "summary": {}, "notes": "", "code": None}
    return {"address": address, "summary": Summary.model_validate_json(row["summary"]),
            "notes": row["notes"], "code": row["code"]}


@router.post("/locker", dependencies=[Depends(origin)])
def save_locker(record: Record, address: str = Depends(owner), db=Depends(database)):
    if record.address != address:
        raise HTTPException(409, "Wallet changed. Reopen your locker before saving.")
    # Keep printed codes working across edits. Unpublishing invalidates all copies.
    code = secrets.token_urlsafe(24) if record.publish else None
    db.execute("""INSERT INTO lockers(address, summary, notes, code) VALUES (?, ?, ?, ?)
                  ON CONFLICT(address) DO UPDATE SET
                  summary=excluded.summary, notes=excluded.notes,
                  code=CASE WHEN excluded.code IS NULL THEN NULL
                            ELSE COALESCE(lockers.code, excluded.code) END""",
               (address, record.summary.model_dump_json(), record.notes, code))
    db.commit()
    return read_locker(address, db)


class CardLink(BaseModel):
    code: str = Field(min_length=1, max_length=64)


@router.post("/emergency", response_model=Summary)
def emergency(link: CardLink, db=Depends(database)):
    # Return only the explicit public fields, never the wallet, private notes or lab data.
    for patient in SAMPLE_PATIENTS:
        if link.code == patient["emergency_code"]:
            allergies, medications, contact = SAMPLE_CARDS[patient["id"]]
            return Summary(name=patient["name"], allergies=allergies, medications=medications,
                           contact=contact, conditions=", ".join(patient["medical_history"]))
    row = db.execute("SELECT summary FROM lockers WHERE code = ?", (link.code,)).fetchone()
    if row is None:
        raise HTTPException(404, "This emergency link is invalid or has been revoked.")
    return Summary.model_validate_json(row["summary"])
