"""CRUD operations for MedAI System."""
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_
from app.models import Patient, MedicalHistory, Prescription, PrescriptionItem, MedicineDB
from app.schemas import PatientCreate, PatientUpdate, HistoryCreate, PrescriptionCreate


# ── Patients ──────────────────────────────────────────
def get_patients(db: Session, skip=0, limit=100, search: str = "") -> List[Patient]:
    q = db.query(Patient)
    if search:
        s = f"%{search}%"
        q = q.filter(or_(Patient.full_name.ilike(s), Patient.contact_phone.ilike(s)))
    return q.order_by(Patient.created_at.desc()).offset(skip).limit(limit).all()

def get_patient(db: Session, patient_id: int) -> Optional[Patient]:
    return db.query(Patient).filter(Patient.id == patient_id).first()

def create_patient(db: Session, data: PatientCreate) -> Patient:
    p = Patient(**data.model_dump())
    db.add(p); db.commit(); db.refresh(p)
    return p

def update_patient(db: Session, patient_id: int, data: PatientUpdate) -> Optional[Patient]:
    p = db.query(Patient).filter(Patient.id == patient_id).first()
    if not p: return None
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(p, k, v)
    p.updated_at = datetime.utcnow()
    db.commit(); db.refresh(p)
    return p

def delete_patient(db: Session, patient_id: int) -> bool:
    p = db.query(Patient).filter(Patient.id == patient_id).first()
    if not p: return False
    db.delete(p); db.commit()
    return True

def count_patients(db: Session) -> int:
    return db.query(func.count(Patient.id)).scalar() or 0

def count_high_risk(db: Session) -> int:
    return db.query(func.count(Patient.id)).filter(
        or_(Patient.heart_disease == True, Patient.kidney_disease == True,
            (Patient.diabetes == True) & (Patient.hypertension == True))
    ).scalar() or 0


# ── Medical History ────────────────────────────────────
def get_patient_history(db: Session, patient_id: int) -> List[MedicalHistory]:
    return db.query(MedicalHistory).filter(
        MedicalHistory.patient_id == patient_id
    ).order_by(MedicalHistory.visit_date.desc()).all()

def get_history_entry(db: Session, entry_id: int) -> Optional[MedicalHistory]:
    return db.query(MedicalHistory).filter(MedicalHistory.id == entry_id).first()

def create_history(db: Session, data: HistoryCreate) -> MedicalHistory:
    payload = data.model_dump()
    if payload.get("visit_date"):
        try:
            payload["visit_date"] = datetime.fromisoformat(payload["visit_date"])
        except Exception:
            payload["visit_date"] = datetime.utcnow()
    else:
        payload["visit_date"] = datetime.utcnow()
    h = MedicalHistory(**payload)
    db.add(h); db.commit(); db.refresh(h)
    return h

def delete_history(db: Session, entry_id: int) -> bool:
    h = db.query(MedicalHistory).filter(MedicalHistory.id == entry_id).first()
    if not h: return False
    db.delete(h); db.commit()
    return True

def count_visits(db: Session) -> int:
    return db.query(func.count(MedicalHistory.id)).scalar() or 0


# ── Prescriptions ──────────────────────────────────────
def get_patient_prescriptions(db: Session, patient_id: int) -> List[Prescription]:
    return (db.query(Prescription)
            .options(joinedload(Prescription.items))
            .filter(Prescription.patient_id == patient_id)
            .order_by(Prescription.prescribed_date.desc()).all())

def get_prescription(db: Session, prescription_id: int) -> Optional[Prescription]:
    return (db.query(Prescription)
            .options(joinedload(Prescription.items))
            .filter(Prescription.id == prescription_id).first())

def create_prescription(db: Session, data: PrescriptionCreate) -> Prescription:
    items_data = data.items
    payload = data.model_dump(exclude={"items"})
    rx = Prescription(**payload)
    db.add(rx); db.flush()
    for item in items_data:
        pi = PrescriptionItem(**item.model_dump(), prescription_id=rx.id)
        db.add(pi)
    db.commit(); db.refresh(rx)
    return rx

def delete_prescription(db: Session, prescription_id: int) -> bool:
    rx = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    if not rx: return False
    db.delete(rx); db.commit()
    return True

def count_prescriptions(db: Session) -> int:
    return db.query(func.count(Prescription.id)).scalar() or 0


# ── Medicine DB ────────────────────────────────────────
def search_medicines(db: Session, q: str) -> List[MedicineDB]:
    s = f"%{q}%"
    return db.query(MedicineDB).filter(
        or_(MedicineDB.name.ilike(s), MedicineDB.generic_name.ilike(s),
            MedicineDB.drug_class.ilike(s), MedicineDB.indications.ilike(s))
    ).limit(20).all()

def get_all_medicines(db: Session) -> List[MedicineDB]:
    return db.query(MedicineDB).order_by(MedicineDB.name).all()
