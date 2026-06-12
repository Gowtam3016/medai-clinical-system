"""
SQLAlchemy ORM Models for MedAI Medical Recommendation System.
Entities: Patient, MedicalHistory, Prescription, PrescriptionItem, Medicine
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Float,
    ForeignKey, Boolean, Enum
)
from sqlalchemy.orm import relationship
import enum
from app.database import Base


class GenderEnum(str, enum.Enum):
    male = "male"
    female = "female"
    other = "other"


class RiskLevel(str, enum.Enum):
    low = "low"
    moderate = "moderate"
    high = "high"
    critical = "critical"


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(200), nullable=False)
    date_of_birth = Column(String(20), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(10), nullable=False)
    blood_group = Column(String(5), nullable=True)
    contact_phone = Column(String(20), nullable=True)
    contact_email = Column(String(100), nullable=True)
    address = Column(Text, nullable=True)
    emergency_contact = Column(String(200), nullable=True)
    # Comma-separated
    allergies = Column(Text, nullable=True, default="")
    chronic_conditions = Column(Text, nullable=True, default="")
    current_medications = Column(Text, nullable=True, default="")
    smoking = Column(Boolean, default=False)
    alcohol = Column(Boolean, default=False)
    diabetes = Column(Boolean, default=False)
    hypertension = Column(Boolean, default=False)
    heart_disease = Column(Boolean, default=False)
    kidney_disease = Column(Boolean, default=False)
    liver_disease = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    medical_history = relationship("MedicalHistory", back_populates="patient", cascade="all, delete-orphan")
    prescriptions = relationship("Prescription", back_populates="patient", cascade="all, delete-orphan")


class MedicalHistory(Base):
    __tablename__ = "medical_history"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    visit_date = Column(DateTime, default=datetime.utcnow)
    chief_complaint = Column(Text, nullable=False)
    symptoms = Column(Text, nullable=True)        # comma-separated
    diagnosis = Column(Text, nullable=True)
    doctor_name = Column(String(200), nullable=True)
    department = Column(String(100), nullable=True)
    vital_bp_systolic = Column(Integer, nullable=True)
    vital_bp_diastolic = Column(Integer, nullable=True)
    vital_heart_rate = Column(Integer, nullable=True)
    vital_temperature = Column(Float, nullable=True)
    vital_weight = Column(Float, nullable=True)
    vital_spo2 = Column(Float, nullable=True)
    lab_notes = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    follow_up_date = Column(String(20), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    patient = relationship("Patient", back_populates="medical_history")
    prescriptions = relationship("Prescription", back_populates="visit", cascade="all, delete-orphan")


class Prescription(Base):
    __tablename__ = "prescriptions"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    visit_id = Column(Integer, ForeignKey("medical_history.id", ondelete="CASCADE"), nullable=True)
    prescribed_date = Column(DateTime, default=datetime.utcnow)
    doctor_name = Column(String(200), nullable=True)
    diagnosis_summary = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    patient = relationship("Patient", back_populates="prescriptions")
    visit = relationship("MedicalHistory", back_populates="prescriptions")
    items = relationship("PrescriptionItem", back_populates="prescription", cascade="all, delete-orphan")


class PrescriptionItem(Base):
    __tablename__ = "prescription_items"

    id = Column(Integer, primary_key=True, index=True)
    prescription_id = Column(Integer, ForeignKey("prescriptions.id", ondelete="CASCADE"), nullable=False)
    medicine_name = Column(String(200), nullable=False)
    generic_name = Column(String(200), nullable=True)
    dosage = Column(String(100), nullable=True)
    frequency = Column(String(100), nullable=True)
    duration = Column(String(100), nullable=True)
    route = Column(String(50), nullable=True, default="oral")
    instructions = Column(Text, nullable=True)
    quantity = Column(String(50), nullable=True)

    prescription = relationship("Prescription", back_populates="items")


class MedicineDB(Base):
    """Master medicine database for suggestions and interaction checks."""
    __tablename__ = "medicine_db"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, unique=True)
    generic_name = Column(String(200), nullable=True)
    drug_class = Column(String(100), nullable=True)
    indications = Column(Text, nullable=True)       # comma-separated diagnoses/symptoms
    contraindications = Column(Text, nullable=True)  # comma-separated conditions
    side_effects = Column(Text, nullable=True)
    interactions = Column(Text, nullable=True)       # comma-separated drug names
    standard_dosage = Column(String(200), nullable=True)
    standard_frequency = Column(String(100), nullable=True)
    standard_duration = Column(String(100), nullable=True)
    requires_monitoring = Column(Boolean, default=False)
    pregnancy_safe = Column(Boolean, nullable=True)
    category = Column(String(100), nullable=True)
