# Medical Image Analysis System (MVP)

University demo MVP: patient auth, medical image upload/preview, and chest X-ray analysis with a curated NLP explanation.

**Database used on this machine:** **SQLite** (`database/medical_images.db`).  
MySQL is installed locally but the server was not running, so the app defaults to SQLite with the same conceptual schema (`database/schema.sql`). Set `DB_ENGINE=mysql` in `.env` if you start MySQL later.

---

## Features (MVP)

1. Patient **register / login / logout** (hashed passwords, session auth)
2. **Upload** JPG/JPEG/PNG (X-Ray, CT, MRI, Ultrasound) → preview + save to disk + DB
3. **Analyze** chest X-ray with CV + NLP explanation on the results page  
   - CT / MRI / Ultrasound → `analysis_available=false` (never fake predictions)

---

## Medical disclaimer

**This system is not a substitute for professional medical evaluation.**  
Results are for academic demonstration only. Confidence scores are **model scores**, not disease probabilities. The demo classifier is labeled `DemoChestXRayClassifier`; production would use DenseNet121 / a fine-tuned model.

---

## Setup (≈5 minutes)

### 1. Create virtualenv & install dependencies

> **macOS tip:** If `python3` points to Python 3.14+, prefer the system interpreter so Pillow installs from a binary wheel:
> `/usr/bin/python3 -m venv .venv`

```bash
cd medical_image_system
/usr/bin/python3 -m venv .venv     # or: python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env if needed (secret key, port). Default DB is SQLite.
```

### 3. Initialize the database

Tables are created automatically on first app start (`init_db()` in `backend/database.py`).  
No manual SQL step is required for SQLite.

Optional seed users (create via UI, or use the demo walkthrough below).

### 4. Run the app (one command)

```bash
python backend/app.py
```

Open: **http://127.0.0.1:5000/**

---

## Demo walkthrough (for teacher)

1. Open http://127.0.0.1:5000/ → **Register** a new patient (or log in).
2. From the dashboard, click **Upload new image**.
3. Select modality **X-Ray**, choose a JPG/PNG chest image, preview, then **Upload**.
4. Click **Analyze & view results** → see classification, confidence score, NLP explanation, symptoms, specialist, sources, and the large medical disclaimer.
5. Upload again with modality **MRI** (or CT / Ultrasound) → analyze → see **analysis not available** (no fake AI label).
6. Click **Log out** → confirm you are returned to the login page.

### Suggested sample accounts (create once via Register)

| Email | Password | Name |
|-------|----------|------|
| `patient1@demo.edu` | `demo123` | Demo Patient One |
| `patient2@demo.edu` | `demo123` | Demo Patient Two |

Patients can only access their own images.

---

## API endpoints

| Method | Path | Auth |
|--------|------|------|
| POST | `/api/auth/register` | No |
| POST | `/api/auth/login` | No |
| POST | `/api/auth/logout` | Yes |
| GET | `/api/patient/profile` | Yes |
| POST | `/api/images/upload` | Yes |
| GET | `/api/images` | Yes |
| GET | `/api/images/<id>` | Yes |
| GET | `/api/images/<id>/file` | Yes (preview) |
| POST | `/api/images/<id>/analyze` | Yes |
| GET | `/api/images/<id>/results` | Yes |

Architecture: **Frontend → Flask backend → CV / NLP / DB** (frontend never talks to CV/NLP/DB directly).

---

## Project layout

```
medical_image_system/
├── frontend/          # Bootstrap 5 UI (served by Flask)
├── backend/           # Flask app, routes, services
├── computer_vision/   # CV pipeline + DemoChestXRayClassifier
├── nlp/               # Curated explanations (medical_conditions.json)
├── storage/uploads/   # Original uploaded images
├── database/          # schema.sql + SQLite file
└── README.md
```

---

## Notes for graders

- Bad file types return a clear error (no crash).
- Original uploads are never modified.
- Demo classifier is **deterministic** (seeded by image file hash).
- Coming soon (not in MVP): chatbot, doctor search, PDF reports, Grad-CAM polish, full medical history UI.
