"""All API routes for MedAI System."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app import crud
from app.schemas import (
    PatientCreate, PatientUpdate, PatientResponse, PatientListResponse,
    HistoryCreate, HistoryResponse,
    PrescriptionCreate, PrescriptionResponse,
    SuggestionRequest, SuggestionResponse,
    RiskAnalysis, DashboardStats
)
from app.services.medical_ai import get_medicine_suggestions, compute_risk_analysis

router = APIRouter()

# ─── Dashboard ────────────────────────────────────────────────────────────────
@router.get("/dashboard", response_model=DashboardStats, tags=["Dashboard"])
def dashboard(db: Session = Depends(get_db)):
    patients = crud.get_patients(db, limit=5)
    return DashboardStats(
        total_patients=crud.count_patients(db),
        total_visits=crud.count_visits(db),
        total_prescriptions=crud.count_prescriptions(db),
        high_risk_patients=crud.count_high_risk(db),
        recent_patients=patients,
    )

# ─── Patients ─────────────────────────────────────────────────────────────────
@router.get("/patients", response_model=List[PatientListResponse], tags=["Patients"])
def list_patients(skip: int = 0, limit: int = 100, search: str = "", db: Session = Depends(get_db)):
    return crud.get_patients(db, skip=skip, limit=limit, search=search)

@router.get("/patients/{pid}", response_model=PatientResponse, tags=["Patients"])
def get_patient(pid: int, db: Session = Depends(get_db)):
    p = crud.get_patient(db, pid)
    if not p: raise HTTPException(404, "Patient not found")
    return p

@router.post("/patients", response_model=PatientResponse, status_code=201, tags=["Patients"])
def create_patient(data: PatientCreate, db: Session = Depends(get_db)):
    return crud.create_patient(db, data)

@router.put("/patients/{pid}", response_model=PatientResponse, tags=["Patients"])
def update_patient(pid: int, data: PatientUpdate, db: Session = Depends(get_db)):
    p = crud.update_patient(db, pid, data)
    if not p: raise HTTPException(404, "Patient not found")
    return p

@router.delete("/patients/{pid}", tags=["Patients"])
def delete_patient(pid: int, db: Session = Depends(get_db)):
    if not crud.delete_patient(db, pid): raise HTTPException(404, "Patient not found")
    return {"message": "Patient deleted"}

# ─── Medical History ──────────────────────────────────────────────────────────
@router.get("/patients/{pid}/history", response_model=List[HistoryResponse], tags=["History"])
def get_history(pid: int, db: Session = Depends(get_db)):
    return crud.get_patient_history(db, pid)

@router.post("/history", response_model=HistoryResponse, status_code=201, tags=["History"])
def create_history(data: HistoryCreate, db: Session = Depends(get_db)):
    return crud.create_history(db, data)

@router.delete("/history/{entry_id}", tags=["History"])
def delete_history(entry_id: int, db: Session = Depends(get_db)):
    if not crud.delete_history(db, entry_id): raise HTTPException(404, "History entry not found")
    return {"message": "Deleted"}

# ─── Prescriptions ────────────────────────────────────────────────────────────
@router.get("/patients/{pid}/prescriptions", response_model=List[PrescriptionResponse], tags=["Prescriptions"])
def get_prescriptions(pid: int, db: Session = Depends(get_db)):
    return crud.get_patient_prescriptions(db, pid)

@router.post("/prescriptions", response_model=PrescriptionResponse, status_code=201, tags=["Prescriptions"])
def create_prescription(data: PrescriptionCreate, db: Session = Depends(get_db)):
    return crud.create_prescription(db, data)

@router.delete("/prescriptions/{rx_id}", tags=["Prescriptions"])
def delete_prescription(rx_id: int, db: Session = Depends(get_db)):
    if not crud.delete_prescription(db, rx_id): raise HTTPException(404, "Prescription not found")
    return {"message": "Deleted"}

# ─── Medicine Suggestions ─────────────────────────────────────────────────────
@router.post("/suggest", response_model=SuggestionResponse, tags=["AI"])
def suggest_medicines(req: SuggestionRequest, db: Session = Depends(get_db)):
    return get_medicine_suggestions(db, req.patient_id, req.symptoms or "", req.diagnosis or "")

# ─── Risk Analysis ────────────────────────────────────────────────────────────
@router.get("/patients/{pid}/risk", response_model=RiskAnalysis, tags=["AI"])
def risk_analysis(pid: int, db: Session = Depends(get_db)):
    result = compute_risk_analysis(db, pid)
    if not result: raise HTTPException(404, "Patient not found")
    return result

# ─── Medicines DB ─────────────────────────────────────────────────────────────
@router.get("/medicines", tags=["Medicines"])
def list_medicines(q: str = "", db: Session = Depends(get_db)):
    if q: return crud.search_medicines(db, q)
    return crud.get_all_medicines(db)
