# ASD Screening App (Q-CHAT-10)

A web application for ASD (Autism Spectrum Disorder) screening using the Q-CHAT-10 questionnaire. Built with **FastAPI** (Python backend) and **Vanilla JS + HTML/CSS** frontend. Supports **user registration**, **login**, and **prediction** using a trained machine learning model (`asd_model.joblib`).

---

## Features

- User registration & login  
- Dynamic Q-CHAT-10 questionnaire  
- Prediction with probability output  
- Responsive design  
- Simple static frontend

---

## Project Structure

asd_project/
│
├─ backend/
│ ├─ app.py # FastAPI backend
│ ├─ model/
│ │ └─ asd_model.joblib # Trained ML model
│ ├─ static/
│ │ ├─ index.html # Login/Register page
│ │ ├─ questions.html # Questions page (optional, can be empty, JS generates questions)
│ │ ├─ script.js # Frontend JS
│ │ └─ style.css # Styles
│ └─ data/
│ └─ users.json # Registered users


---

## Prerequisites

- Python 3.9+  
- `pip` package manager  
- (Optional) Git for version control

---

## Setup Instructions

1. **Clone the repository** (or navigate to your project folder):

```bash
git clone <your-repo-url>
cd asd_project/backend

Create a virtual environment (recommended):


python -m venv venv



Activate virtual environment:




Windows:


venv\Scripts\activate



macOS / Linux:


source venv/bin/activate



Install dependencies:


pip install fastapi uvicorn pandas numpy scikit-learn joblib



Ensure required files exist:




model/asd_model.joblib → Your trained ML model


static/index.html → Login/Register page


static/script.js → JS file (the updated version we fixed)


static/style.css → CSS for styling



Running the App
uvicorn app:app --reload



Open in browser: http://127.0.0.1:8000


Register a new user


Login → redirected to /questions


Fill out the Q-CHAT-10 questions → Predict → results appear



GitHub Push Instructions


Initialize Git (if not already):


git init



Add all files:


git add .



Commit changes:


git commit -m "Initial commit – ASD Screening App with FastAPI and Q-CHAT-10"



Create a new repository on GitHub
(Go to GitHub → New Repository → copy URL)


Add remote origin:


git remote add origin https://github.com/<username>/<repo>.git



Push to GitHub:


git branch -M main
git push -u origin main


Notes


All <select> IDs in the questions page remain A1…A10 so the backend works.


Qchat-10-Score is calculated dynamically in script.js.


Users are stored in data/users.json in JSON format.



Optional Improvements


Use database (SQLite/PostgreSQL) instead of JSON for users


Add password hashing with salt for extra security


Improve UI/UX with frameworks like Bootstrap or Tailwind



You can **copy all of this** and save it as `README.md` in your project root.  

If you want, I can also give a **`.gitignore`** next so your `venv/` and other temporary files are ignored when pushing to GitHub. Do you want me to do that?
