"""Pydantic v2 schemas for MedAI System."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class PatientBase(BaseModel):
    full_name: str
    date_of_birth: str
    age: int
    gender: str
    blood_group: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    address: Optional[str] = None
    emergency_contact: Optional[str] = None
    allergies: Optional[str] = ""
    chronic_conditions: Optional[str] = ""
    current_medications: Optional[str] = ""
    smoking: bool = False
    alcohol: bool = False
    diabetes: bool = False
    hypertension: bool = False
    heart_disease: bool = False
    kidney_disease: bool = False
    liver_disease: bool = False

class PatientCreate(PatientBase): pass

class PatientUpdate(BaseModel):
    full_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    blood_group: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    address: Optional[str] = None
    emergency_contact: Optional[str] = None
    allergies: Optional[str] = None
    chronic_conditions: Optional[str] = None
    current_medications: Optional[str] = None
    smoking: Optional[bool] = None
    alcohol: Optional[bool] = None
    diabetes: Optional[bool] = None
    hypertension: Optional[bool] = None
    heart_disease: Optional[bool] = None
    kidney_disease: Optional[bool] = None
    liver_disease: Optional[bool] = None

class PatientResponse(PatientBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class PatientListResponse(BaseModel):
    id: int
    full_name: str
    age: int
    gender: str
    blood_group: Optional[str] = None
    contact_phone: Optional[str] = None
    chronic_conditions: Optional[str] = ""
    created_at: datetime
    model_config = {"from_attributes": True}

class HistoryCreate(BaseModel):
    patient_id: int
    visit_date: Optional[str] = None
    chief_complaint: str
    symptoms: Optional[str] = ""
    diagnosis: Optional[str] = ""
    doctor_name: Optional[str] = None
    department: Optional[str] = None
    vital_bp_systolic: Optional[int] = None
    vital_bp_diastolic: Optional[int] = None
    vital_heart_rate: Optional[int] = None
    vital_temperature: Optional[float] = None
    vital_weight: Optional[float] = None
    vital_spo2: Optional[float] = None
    lab_notes: Optional[str] = None
    notes: Optional[str] = None
    follow_up_date: Optional[str] = None

class HistoryResponse(HistoryCreate):
    id: int
    created_at: datetime
    model_config = {"from_attributes": True}

class PrescriptionItemCreate(BaseModel):
    medicine_name: str
    generic_name: Optional[str] = None
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    duration: Optional[str] = None
    route: Optional[str] = "oral"
    instructions: Optional[str] = None
    quantity: Optional[str] = None

class PrescriptionItemResponse(PrescriptionItemCreate):
    id: int
    prescription_id: int
    model_config = {"from_attributes": True}

class PrescriptionCreate(BaseModel):
    patient_id: int
    visit_id: Optional[int] = None
    doctor_name: Optional[str] = None
    diagnosis_summary: Optional[str] = None
    notes: Optional[str] = None
    items: List[PrescriptionItemCreate] = []

class PrescriptionResponse(BaseModel):
    id: int
    patient_id: int
    visit_id: Optional[int] = None
    prescribed_date: datetime
    doctor_name: Optional[str] = None
    diagnosis_summary: Optional[str] = None
    is_active: bool
    notes: Optional[str] = None
    created_at: datetime
    items: List[PrescriptionItemResponse] = []
    model_config = {"from_attributes": True}

class SuggestionRequest(BaseModel):
    patient_id: int
    symptoms: Optional[str] = ""
    diagnosis: Optional[str] = ""

class MedicineSuggestion(BaseModel):
    medicine_name: str
    generic_name: Optional[str] = None
    drug_class: Optional[str] = None
    standard_dosage: Optional[str] = None
    standard_frequency: Optional[str] = None
    standard_duration: Optional[str] = None
    match_reason: str
    warnings: List[str] = []
    confidence: float

class SuggestionResponse(BaseModel):
    patient_id: int
    symptoms: str
    diagnosis: str
    suggestions: List[MedicineSuggestion]
    warnings: List[str] = []

class RiskFactor(BaseModel):
    factor: str
    score: float
    level: str
    detail: str

class RiskAnalysis(BaseModel):
    patient_id: int
    patient_name: str
    overall_score: float
    overall_level: str
    cardiovascular_score: float
    metabolic_score: float
    renal_score: float
    factors: List[RiskFactor]
    drug_interactions: List[str] = []
    allergy_risks: List[str] = []
    recommendations: List[str] = []

class DashboardStats(BaseModel):
    total_patients: int
    total_visits: int
    total_prescriptions: int
    high_risk_patients: int
    recent_patients: List[PatientListResponse]
