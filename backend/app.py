# backend/app.py
import os
import json
import hashlib
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import joblib
import pandas as pd
import numpy as np

# ---------- CONFIG ----------
BASE_DIR = os.path.dirname(__file__) or "."
MODEL_PATH = os.path.join(BASE_DIR, "model", "asd_model.joblib")
STATIC_DIR = os.path.join(BASE_DIR, "static")
DATA_DIR = os.path.join(BASE_DIR, "data")
USERS_FILE = os.path.join(DATA_DIR, "users.json")

# ---------- APP ----------
app = FastAPI(title="ASD Screening App (Registration + Login)")

# Mount static
if not os.path.isdir(STATIC_DIR):
    raise RuntimeError(f"Static folder not found at {STATIC_DIR}. Create backend/static and add files.")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Ensure data dir exists
os.makedirs(DATA_DIR, exist_ok=True)
if not os.path.exists(USERS_FILE):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump([], f)

# Load model
if not os.path.exists(MODEL_PATH):
    raise RuntimeError(f"Model not found at {MODEL_PATH}. Place your asd_model.joblib there.")
model = joblib.load(MODEL_PATH)

# Feature names (prefer model.feature_names_in_)
try:
    FEATURE_NAMES = list(model.feature_names_in_)
except Exception:
    FEATURE_NAMES = [
        'A1','A2','A3','A4','A5','A6','A7','A8','A9','A10',
        'Age_Mons','Qchat-10-Score','Sex','Ethnicity','Jaundice','Family_mem_with_ASD'
    ]


# ---------- Helper functions ----------
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def load_users() -> list:
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_users(users: list):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)

def find_user(username: str):
    users = load_users()
    for u in users:
        if u.get("username") == username:
            return u
    return None

# Simple encoders (adjust if your training used different mapping)
def encode_sex(v):
    if v is None: return 0
    s = str(v).strip().lower()
    if s in ("male","m"): return 0
    if s in ("female","f"): return 1
    try: return int(v)
    except: return 0

def encode_jaundice(v):
    if v is None: return 0
    s = str(v).strip().lower()
    return 1 if s in ("yes","y","true","1") else 0

def encode_family(v):
    if v is None: return 0
    s = str(v).strip().lower()
    return 1 if s in ("yes","y","true","1") else 0

def encode_ethnicity(v):
    if v is None: return 0
    s = str(v).strip().lower()
    if "white" in s: return 0
    if "middle" in s or "eastern" in s: return 1
    if "hispanic" in s: return 2
    if "asian" in s: return 3
    if "black" in s: return 4
    return 5


# ---------- Routes: serve pages ----------
@app.get("/", response_class=HTMLResponse)
async def index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))

@app.get("/questions", response_class=HTMLResponse)
async def questions_page():
    return FileResponse(os.path.join(STATIC_DIR, "questions.html"))


# ---------- API: register/login ----------
@app.post("/api/register")
async def api_register(request: Request):
    data = await request.json()
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username or not password:
        raise HTTPException(status_code=400, detail="username and password are required")

    if find_user(username):
        raise HTTPException(status_code=400, detail="User already exists")

    hashed = hash_password(password)
    users = load_users()
    users.append({"username": username, "password": hashed})
    save_users(users)
    return {"ok": True, "message": "Registered successfully"}

@app.post("/api/login")
async def api_login(request: Request):
    data = await request.json()
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username or not password:
        raise HTTPException(status_code=400, detail="username and password are required")

    user = find_user(username)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid username or password")

    if user.get("password") != hash_password(password):
        raise HTTPException(status_code=400, detail="Invalid username or password")

    return {"ok": True, "message": "Login successful"}


# ---------- API: prediction ----------
@app.post("/api/predict")
async def api_predict(request: Request):
    payload = await request.json()

    # A1..A10 validation
    a_vals = []
    try:
        for i in range(1, 11):
            key = f"A{i}"
            if key not in payload:
                raise HTTPException(status_code=400, detail=f"Missing field: {key}")
            a_vals.append(int(payload.get(key, 0)))
    except ValueError:
        raise HTTPException(status_code=400, detail="A1..A10 must be integer numbers")

    # Age
    try:
        age = int(payload.get("Age_Mons", 0))
    except Exception:
        raise HTTPException(status_code=400, detail="Age_Mons must be integer")

    # Qchat-10-Score key (hyphenated) — either provided or compute
    qkey = "Qchat-10-Score"
    if qkey in payload:
        try:
            qscore = int(payload[qkey])
        except Exception:
            raise HTTPException(status_code=400, detail=f"{qkey} must be integer")
    else:
        qscore = sum(a_vals)

    # encode categorical
    sex = encode_sex(payload.get("Sex"))
    ethnicity = encode_ethnicity(payload.get("Ethnicity"))
    jaundice = encode_jaundice(payload.get("Jaundice"))
    family = encode_family(payload.get("Family_mem_with_ASD"))

    # Build input row in model order
    row = []
    for fname in FEATURE_NAMES:
        if fname.startswith("A") and fname[1:].isdigit():
            row.append(int(payload.get(fname, 0)))
        elif fname == "Age_Mons":
            row.append(age)
        elif fname == qkey:
            row.append(qscore)
        elif fname == "Sex":
            row.append(sex)
        elif fname == "Ethnicity":
            row.append(ethnicity)
        elif fname == "Jaundice":
            row.append(jaundice)
        elif fname == "Family_mem_with_ASD":
            row.append(family)
        else:
            row.append(payload.get(fname, 0))

    # DataFrame
    X = pd.DataFrame([row], columns=FEATURE_NAMES).astype(float).replace({np.nan: 0})

    # Predict
    try:
        proba = model.predict_proba(X)[0]
        prob_yes = float(proba[1]) if len(proba) == 2 else float(np.max(proba))
        pred_raw = model.predict(X)[0]
        pred_label = "ASD" if int(pred_raw) == 1 else "No ASD"
        return {"prediction": pred_label, "probability": round(prob_yes*100, 2)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
