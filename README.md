# MedAI — Clinical Recommendation System

> AI-powered patient management, medicine recommendations, multi-factor risk analysis, and clinical visit record management.

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Local-003B57?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Features

### Patient Management
- Full CRUD for 100+ patients with demographics, risk flags, allergies, and chronic conditions
- Search by name or phone number
- Color-coded patient cards with condition badges

### Medical History & Visits
- Record clinical visits with vitals (BP, Heart Rate, Temp, Weight, SpO2)
- Lab notes, doctor notes, and follow-up scheduling
- Full visit timeline per patient

### Prescription Management
- Create multi-medicine prescriptions linked to visits
- Track active vs inactive prescriptions
- Full prescription history with dosage, frequency, and instructions

### Medicine AI — Recommendation Engine
- **130-medicine database** across 15+ drug classes (Antibiotics, Cardiovascular, Antidiabetics, Analgesics, Psychiatric, Neurological, Respiratory, GI, Dermatology, Oncology, and more)
- Symptom + diagnosis keyword matching with confidence scoring (0–100%)
- **Allergy alerts** — blocks medicines the patient is allergic to
- **Drug interaction checks** against current medications
- **Contraindication filtering** — reduces confidence for renal/hepatic/cardiac patients
- Top 10 ranked suggestions with clinical warnings

### Risk Analysis Engine
- **Multi-factor risk scoring** across 3 domains:
  - **Cardiovascular** (age, hypertension, heart disease, AF, smoking, alcohol)
  - **Metabolic** (diabetes, hyperlipidemia, obesity heuristic, thyroid)
  - **Renal/Hepatic** (CKD, liver disease, hepatitis)
- **30+ chronic condition keywords** parsed from free-text fields
- **Visit trend analysis** — BP, weight, SpO2 trends from historical vitals
- **Polypharmacy detection** — flags 5+ concurrent medications
- **Age-stratified scoring** — separate risk bands for 50–64, 65–74, 75+
- Overall risk level: Low / Moderate / High / Critical
- Personalized clinical recommendations

### Dashboard
- Aggregated stats: patients, visits, prescriptions, high-risk count
- Recent patients with quick-action navigation
- Quick-launch buttons for all features

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.12, FastAPI, Pydantic v2 |
| Database | SQLite + SQLAlchemy 2.0 ORM |
| Frontend | Vanilla HTML5 / CSS / JavaScript (dark SPA) |
| Server | Uvicorn (ASGI) |
| Testing | Pytest + HTTPX |
| Deploy | Docker, Render, Railway |

---

## Project Structure

```
medai_system/
  app/
    __init__.py
    main.py              # FastAPI app, lifespan, initial seed
    database.py           # SQLite engine + session factory
    models.py             # SQLAlchemy ORM models
    schemas.py            # Pydantic v2 request/response schemas
    crud.py               # Database CRUD operations
    routes/
      api.py              # All REST API endpoints
    services/
      medical_ai.py       # AI suggestion + risk analysis engine
    static/
      css/style.css       # Dark-mode clinical UI stylesheet
      js/app.js           # SPA frontend logic
    templates/
      index.html          # Main HTML template
  seed_data.py            # Generates 100 patients, 130 medicines, 367 visits, 201 Rx
  run.py                  # Development server launcher
  requirements.txt        # Python dependencies
  Dockerfile              # Container build
  docker-compose.yml      # Docker Compose config
  Procfile                # Render / Heroku deploy
  render.yaml             # Render Blueprint
  runtime.txt             # Python version specifier
  .gitignore
```

---

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/medai-clinical-system.git
cd medai-clinical-system
```

### 2. Set up Python environment

```bash
python -m venv .venv

# Windows
.\.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Seed the database

```bash
python seed_data.py
```

This creates `medai.db` with:
- 130 medicines across all therapeutic categories
- 100 patients with realistic demographics and conditions
- 367 medical visit records with vitals and lab data
- 201 prescriptions with multi-medicine line items

### 4. Run the application

```bash
python run.py
```

Open **http://localhost:8001** in your browser.

---

## API Documentation

Swagger UI is available at **http://localhost:8001/api/docs**

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/dashboard` | Dashboard stats + recent patients |
| `GET` | `/api/patients` | List patients (with `?search=`) |
| `POST` | `/api/patients` | Register new patient |
| `GET` | `/api/patients/{id}` | Patient details |
| `PUT` | `/api/patients/{id}` | Update patient |
| `DELETE` | `/api/patients/{id}` | Delete patient |
| `GET` | `/api/patients/{id}/history` | Visit history |
| `POST` | `/api/history` | Add visit record |
| `GET` | `/api/patients/{id}/prescriptions` | Prescriptions |
| `POST` | `/api/prescriptions` | Create prescription |
| `POST` | `/api/suggest` | AI medicine recommendations |
| `GET` | `/api/patients/{id}/risk` | Risk analysis report |
| `GET` | `/api/medicines` | Search medicine database |

---

## Deployment

### Render (Recommended)

1. Push to GitHub
2. Go to [render.com](https://render.com) → New → Web Service
3. Connect your repo
4. Render auto-detects `render.yaml` and deploys

### Docker

```bash
docker-compose up --build -d
```

### Railway

1. Push to GitHub
2. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
3. Railway auto-detects `Procfile` and `runtime.txt`

---

## Medicine Database Categories

The 130-medicine database covers:

| Category | Count | Examples |
|----------|-------|---------|
| Antibiotics | 12 | Amoxicillin, Azithromycin, Vancomycin, Linezolid |
| Cardiovascular | 18 | Amlodipine, Losartan, Warfarin, Apixaban, Digoxin |
| Antidiabetics | 10 | Metformin, Empagliflozin, Liraglutide, Insulin |
| Analgesics/NSAIDs | 9 | Paracetamol, Ibuprofen, Tramadol, Pregabalin |
| Respiratory | 10 | Salbutamol, Tiotropium, Budesonide, Montelukast |
| GI | 10 | Omeprazole, Ondansetron, Lactulose, Mesalazine |
| Psychiatric | 12 | Sertraline, Quetiapine, Lithium, Zolpidem |
| Neurology | 11 | Levodopa, Phenytoin, Sumatriptan, Baclofen |
| Endocrine | 8 | Levothyroxine, Prednisolone, Vitamin D3 |
| Rheumatology | 4 | Methotrexate, Allopurinol, Colchicine |
| Antihistamines | 3 | Cetirizine, Loratadine, Fexofenadine |
| Antimicrobials | 5 | Fluconazole, Acyclovir, Hydroxychloroquine |
| Others | 18 | Tamsulosin, Timolol, Zoledronic acid, etc. |

---

## Screenshots

> After launching, navigate to:
> - **Dashboard** → Overview stats with 100 patients
> - **Patients** → Searchable grid with condition badges
> - **Patient Profile** → Overview, History, Prescriptions, Risk tabs
> - **Medicine AI** → Enter "fever, chest pain" → ranked suggestions
> - **Risk Analysis** → Select elderly patient with CKD → Critical score with gauge

---

## License

MIT License — free for educational and clinical prototype use.

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Commit changes (`git commit -m 'Add new feature'`)
4. Push to branch (`git push origin feature/new-feature`)
5. Open a Pull Request
