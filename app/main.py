"""MedAI System — FastAPI Application Entry Point."""
import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from app.database import init_db
from app.routes.api import router

app = FastAPI(
    title="MedAI — Medical Recommendation System",
    description="AI-powered patient history analysis, medicine suggestions, and risk assessment.",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

app.include_router(router, prefix="/api")


@app.on_event("startup")
async def startup():
    init_db()
    _seed_medicine_db()
    _seed_sample_patients()


def _seed_medicine_db():
    from app.database import SessionLocal
    from app.models import MedicineDB
    db = SessionLocal()
    try:
        if db.query(MedicineDB).count() > 0:
            return
        medicines = [
            # Antibiotics
            MedicineDB(name="Amoxicillin", generic_name="Amoxicillin", drug_class="Penicillin Antibiotic",
                indications="bacterial infection,strep throat,pneumonia,ear infection,urinary tract infection,sinusitis",
                contraindications="penicillin allergy", side_effects="nausea,diarrhea,rash",
                interactions="warfarin,methotrexate", standard_dosage="500mg", standard_frequency="3 times daily",
                standard_duration="7-10 days", category="Antibiotic"),
            MedicineDB(name="Azithromycin", generic_name="Azithromycin", drug_class="Macrolide Antibiotic",
                indications="respiratory infection,pneumonia,bronchitis,sinusitis,chlamydia,ear infection",
                contraindications="liver disease,cardiac arrhythmia", side_effects="nausea,diarrhea,abdominal pain",
                interactions="warfarin,digoxin,antacids", standard_dosage="500mg day 1, then 250mg",
                standard_frequency="once daily", standard_duration="5 days", category="Antibiotic"),
            MedicineDB(name="Ciprofloxacin", generic_name="Ciprofloxacin", drug_class="Fluoroquinolone Antibiotic",
                indications="urinary tract infection,respiratory infection,bone infection,typhoid,gastroenteritis",
                contraindications="pregnancy,age under 18,tendon disorders,renal",
                side_effects="tendon rupture risk,nausea,diarrhea,headache",
                interactions="antacids,warfarin,theophylline,NSAIDs",
                standard_dosage="500mg", standard_frequency="twice daily", standard_duration="7-14 days", category="Antibiotic"),
            MedicineDB(name="Metronidazole", generic_name="Metronidazole", drug_class="Nitroimidazole Antibiotic",
                indications="anaerobic infection,h pylori,giardia,trichomoniasis,dental infection,amoebiasis",
                contraindications="alcohol use,liver disease,first trimester pregnancy",
                side_effects="metallic taste,nausea,peripheral neuropathy",
                interactions="alcohol,warfarin,lithium", standard_dosage="400mg",
                standard_frequency="3 times daily", standard_duration="7 days", category="Antibiotic"),
            # Antihypertensives
            MedicineDB(name="Amlodipine", generic_name="Amlodipine besylate", drug_class="Calcium Channel Blocker",
                indications="hypertension,angina,high blood pressure,cardiovascular",
                contraindications="severe aortic stenosis,heart failure",
                side_effects="peripheral edema,flushing,headache,dizziness",
                interactions="simvastatin,cyclosporine,CYP3A4 inhibitors",
                standard_dosage="5-10mg", standard_frequency="once daily", standard_duration="long-term",
                requires_monitoring=True, category="Cardiovascular"),
            MedicineDB(name="Enalapril", generic_name="Enalapril maleate", drug_class="ACE Inhibitor",
                indications="hypertension,heart failure,high blood pressure,diabetic nephropathy",
                contraindications="pregnancy,bilateral renal artery stenosis,angioedema history,renal",
                side_effects="dry cough,hyperkalemia,hypotension,renal impairment",
                interactions="potassium supplements,NSAIDs,lithium,diuretics",
                standard_dosage="5-10mg", standard_frequency="once to twice daily",
                standard_duration="long-term", requires_monitoring=True, category="Cardiovascular"),
            MedicineDB(name="Losartan", generic_name="Losartan potassium", drug_class="ARB",
                indications="hypertension,heart failure,diabetic nephropathy,high blood pressure",
                contraindications="pregnancy,renal", side_effects="dizziness,hyperkalemia,renal impairment",
                interactions="NSAIDs,potassium,ACE inhibitors,diuretics",
                standard_dosage="50-100mg", standard_frequency="once daily",
                standard_duration="long-term", requires_monitoring=True, category="Cardiovascular"),
            MedicineDB(name="Metoprolol", generic_name="Metoprolol succinate", drug_class="Beta Blocker",
                indications="hypertension,angina,heart failure,heart rate control,arrhythmia,cardiac",
                contraindications="bradycardia,asthma,COPD,heart block",
                side_effects="fatigue,bradycardia,bronchospasm,cold extremities",
                interactions="calcium channel blockers,clonidine,antidiabetics",
                standard_dosage="25-100mg", standard_frequency="once daily",
                standard_duration="long-term", requires_monitoring=True, category="Cardiovascular"),
            # Antidiabetics
            MedicineDB(name="Metformin", generic_name="Metformin hydrochloride", drug_class="Biguanide",
                indications="diabetes,type 2 diabetes,insulin resistance,hyperglycemia,polycystic ovary",
                contraindications="renal,liver disease,heart failure,contrast media",
                side_effects="GI upset,nausea,lactic acidosis (rare),vitamin B12 deficiency",
                interactions="alcohol,contrast dye,cimetidine",
                standard_dosage="500-1000mg", standard_frequency="twice daily with meals",
                standard_duration="long-term", requires_monitoring=True, category="Antidiabetic"),
            MedicineDB(name="Glimepiride", generic_name="Glimepiride", drug_class="Sulfonylurea",
                indications="type 2 diabetes,diabetes,hyperglycemia",
                contraindications="type 1 diabetes,renal,liver disease,sulfa allergy",
                side_effects="hypoglycemia,weight gain,nausea",
                interactions="NSAIDs,warfarin,alcohol,beta blockers,fluconazole",
                standard_dosage="1-4mg", standard_frequency="once daily with breakfast",
                standard_duration="long-term", requires_monitoring=True, category="Antidiabetic"),
            MedicineDB(name="Insulin Glargine", generic_name="Insulin glargine", drug_class="Long-acting Insulin",
                indications="type 1 diabetes,type 2 diabetes,insulin-dependent diabetes",
                contraindications="hypoglycemia", side_effects="hypoglycemia,injection site reaction,weight gain",
                interactions="antidiabetics,beta blockers,corticosteroids,diuretics",
                standard_dosage="10-20 units", standard_frequency="once daily at bedtime",
                standard_duration="long-term", requires_monitoring=True, category="Antidiabetic"),
            # Analgesics / Anti-inflammatory
            MedicineDB(name="Paracetamol", generic_name="Acetaminophen", drug_class="Analgesic/Antipyretic",
                indications="pain,fever,headache,mild pain,arthritis,flu,cold",
                contraindications="liver disease,alcohol use",
                side_effects="hepatotoxicity (overdose),rash",
                interactions="warfarin,alcohol,INH",
                standard_dosage="500-1000mg", standard_frequency="every 4-6 hours as needed",
                standard_duration="short-term", category="Analgesic"),
            MedicineDB(name="Ibuprofen", generic_name="Ibuprofen", drug_class="NSAID",
                indications="pain,inflammation,fever,arthritis,dysmenorrhea,headache,muscle pain",
                contraindications="renal,peptic ulcer,heart failure,pregnancy third trimester",
                side_effects="GI bleeding,renal impairment,fluid retention,cardiovascular risk",
                interactions="warfarin,aspirin,ACE inhibitors,corticosteroids,lithium",
                standard_dosage="400-600mg", standard_frequency="3 times daily with food",
                standard_duration="short-term", category="NSAID"),
            MedicineDB(name="Diclofenac", generic_name="Diclofenac sodium", drug_class="NSAID",
                indications="pain,inflammation,arthritis,post-operative pain,gout,musculoskeletal",
                contraindications="renal,peptic ulcer,heart failure,liver disease,cardiac",
                side_effects="GI upset,hepatotoxicity,renal impairment,cardiovascular risk",
                interactions="warfarin,lithium,methotrexate,ACE inhibitors",
                standard_dosage="50mg", standard_frequency="twice to three times daily",
                standard_duration="short-term", category="NSAID"),
            # Respiratory
            MedicineDB(name="Salbutamol", generic_name="Albuterol", drug_class="Beta-2 Agonist",
                indications="asthma,bronchospasm,COPD,wheezing,shortness of breath,bronchitis",
                contraindications="tachycardia,hyperthyroidism",
                side_effects="tremor,tachycardia,palpitations,hypokalemia",
                interactions="beta blockers,MAOIs,diuretics",
                standard_dosage="2 puffs (100mcg each)", standard_frequency="as needed or 4 times daily",
                standard_duration="as needed", category="Respiratory"),
            MedicineDB(name="Montelukast", generic_name="Montelukast sodium", drug_class="Leukotriene Receptor Antagonist",
                indications="asthma,allergic rhinitis,hay fever,exercise-induced bronchospasm",
                contraindications="psychiatric disorders history",
                side_effects="headache,abdominal pain,neuropsychiatric events",
                interactions="rifampicin,phenobarbital,phenytoin",
                standard_dosage="10mg", standard_frequency="once daily at bedtime",
                standard_duration="long-term", category="Respiratory"),
            # Gastrointestinal
            MedicineDB(name="Omeprazole", generic_name="Omeprazole", drug_class="Proton Pump Inhibitor",
                indications="acid reflux,GERD,peptic ulcer,gastritis,heartburn,h pylori,dyspepsia",
                contraindications="liver disease",
                side_effects="headache,nausea,magnesium deficiency,C. difficile risk",
                interactions="clopidogrel,methotrexate,warfarin,antifungals",
                standard_dosage="20-40mg", standard_frequency="once daily before meals",
                standard_duration="4-8 weeks", category="GI"),
            MedicineDB(name="Domperidone", generic_name="Domperidone", drug_class="Prokinetic",
                indications="nausea,vomiting,gastroparesis,GERD,bloating",
                contraindications="cardiac arrhythmia,prolactinoma,liver disease",
                side_effects="QT prolongation,dry mouth,galactorrhea",
                interactions="ketoconazole,erythromycin,antifungals",
                standard_dosage="10mg", standard_frequency="3 times daily before meals",
                standard_duration="1-2 weeks", category="GI"),
            # Cholesterol
            MedicineDB(name="Atorvastatin", generic_name="Atorvastatin calcium", drug_class="Statin",
                indications="high cholesterol,hyperlipidemia,cardiovascular prevention,dyslipidemia",
                contraindications="liver disease,pregnancy,myopathy",
                side_effects="myopathy,hepatotoxicity,rhabdomyolysis,GI upset",
                interactions="warfarin,cyclosporine,gemfibrozil,niacin,antifungals",
                standard_dosage="10-40mg", standard_frequency="once daily at night",
                standard_duration="long-term", requires_monitoring=True, category="Cardiovascular"),
            # Antihistamines
            MedicineDB(name="Cetirizine", generic_name="Cetirizine hydrochloride", drug_class="Antihistamine",
                indications="allergy,allergic rhinitis,urticaria,hives,hay fever,eczema",
                contraindications="renal",
                side_effects="drowsiness,dry mouth,headache",
                interactions="alcohol,CNS depressants",
                standard_dosage="10mg", standard_frequency="once daily",
                standard_duration="as needed", category="Antihistamine"),
            # Antidepressants
            MedicineDB(name="Sertraline", generic_name="Sertraline hydrochloride", drug_class="SSRI",
                indications="depression,anxiety,OCD,PTSD,panic disorder,social anxiety",
                contraindications="MAOIs use,pimozide",
                side_effects="nausea,sexual dysfunction,insomnia,suicidal ideation (initial)",
                interactions="MAOIs,tramadol,warfarin,lithium,triptans",
                standard_dosage="50-100mg", standard_frequency="once daily",
                standard_duration="minimum 6 months", requires_monitoring=True, category="Psychiatric"),
            # Antifungals
            MedicineDB(name="Fluconazole", generic_name="Fluconazole", drug_class="Triazole Antifungal",
                indications="candidiasis,fungal infection,thrush,cryptococcal meningitis",
                contraindications="liver disease,pregnancy,cardiac",
                side_effects="hepatotoxicity,QT prolongation,rash",
                interactions="warfarin,cyclosporine,tacrolimus,statins,rifampicin",
                standard_dosage="150mg (single) or 200mg", standard_frequency="once daily or single dose",
                standard_duration="1-14 days", category="Antifungal"),
            # Thyroid
            MedicineDB(name="Levothyroxine", generic_name="Levothyroxine sodium", drug_class="Thyroid Hormone",
                indications="hypothyroidism,thyroid deficiency,goiter",
                contraindications="hyperthyroidism,cardiovascular,adrenal insufficiency",
                side_effects="palpitations,weight loss,tremor (if overdosed)",
                interactions="calcium,iron,antacids,warfarin,antidiabetics",
                standard_dosage="50-100mcg", standard_frequency="once daily on empty stomach",
                standard_duration="long-term", requires_monitoring=True, category="Endocrine"),
        ]
        for m in medicines:
            db.add(m)
        db.commit()
    finally:
        db.close()


def _seed_sample_patients():
    from app.database import SessionLocal
    from app.models import Patient, MedicalHistory, Prescription, PrescriptionItem
    db = SessionLocal()
    try:
        if db.query(Patient).count() > 0:
            return
        from datetime import datetime, timedelta

        patients_data = [
            dict(full_name="Rajesh Kumar", date_of_birth="1958-03-15", age=67, gender="male",
                 blood_group="B+", contact_phone="+91-9876543210",
                 allergies="Penicillin", chronic_conditions="Hypertension, Type 2 Diabetes",
                 current_medications="Metformin, Amlodipine",
                 diabetes=True, hypertension=True, smoking=True, heart_disease=False),
            dict(full_name="Priya Sharma", date_of_birth="1985-07-22", age=40, gender="female",
                 blood_group="O+", contact_phone="+91-9876543211",
                 allergies="Sulfa drugs", chronic_conditions="Asthma",
                 current_medications="Salbutamol", diabetes=False, hypertension=False),
            dict(full_name="Mohammed Al-Hassan", date_of_birth="1945-11-05", age=79, gender="male",
                 blood_group="A-", contact_phone="+91-9876543212",
                 allergies="NSAIDs, Aspirin", chronic_conditions="Heart Disease, CKD, Hypertension",
                 current_medications="Losartan, Atorvastatin",
                 diabetes=True, hypertension=True, heart_disease=True, kidney_disease=True),
            dict(full_name="Anita Patel", date_of_birth="1992-04-30", age=33, gender="female",
                 blood_group="AB+", contact_phone="+91-9876543213",
                 allergies="", chronic_conditions="Anxiety, GERD",
                 current_medications="Omeprazole, Sertraline", diabetes=False, hypertension=False),
        ]

        for pd in patients_data:
            p = Patient(**pd)
            db.add(p)
        db.flush()

        all_patients = db.query(Patient).all()

        # Medical History for patient 1
        h1 = MedicalHistory(
            patient_id=all_patients[0].id,
            visit_date=datetime.utcnow() - timedelta(days=30),
            chief_complaint="Chest pain, breathlessness",
            symptoms="chest pain,shortness of breath,fatigue,dizziness",
            diagnosis="Hypertensive urgency, Uncontrolled diabetes",
            doctor_name="Dr. Vikram Nair", department="Cardiology",
            vital_bp_systolic=180, vital_bp_diastolic=110,
            vital_heart_rate=98, vital_temperature=37.2,
            vital_weight=88.5, vital_spo2=96.0,
            notes="Patient admitted for BP control. HbA1c 9.2%. Referred to endocrinology.",
        )
        db.add(h1); db.flush()

        rx1 = Prescription(
            patient_id=all_patients[0].id, visit_id=h1.id,
            doctor_name="Dr. Vikram Nair", diagnosis_summary="Hypertensive urgency",
            notes="Monitor BP twice daily",
        )
        db.add(rx1); db.flush()
        for item in [
            PrescriptionItem(prescription_id=rx1.id, medicine_name="Amlodipine", dosage="10mg", frequency="Once daily", duration="30 days", instructions="Take in the morning"),
            PrescriptionItem(prescription_id=rx1.id, medicine_name="Metformin", dosage="1000mg", frequency="Twice daily", duration="30 days", instructions="Take with meals"),
        ]:
            db.add(item)

        # History for patient 3 (high risk)
        h3 = MedicalHistory(
            patient_id=all_patients[2].id,
            visit_date=datetime.utcnow() - timedelta(days=7),
            chief_complaint="Oedema, decreased urine output",
            symptoms="swelling,oedema,shortness of breath,decreased urine output",
            diagnosis="CKD progression, Fluid overload",
            doctor_name="Dr. Anjali Mehta", department="Nephrology",
            vital_bp_systolic=160, vital_bp_diastolic=95,
            vital_heart_rate=88, vital_temperature=37.0,
            vital_weight=74.0, vital_spo2=94.0,
            lab_notes="Creatinine 3.8, eGFR 18, BUN 62, Potassium 5.8",
            notes="Stage 4 CKD. Dialysis planning initiated.",
        )
        db.add(h3)
        db.commit()
    finally:
        db.close()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/health")
def health():
    return {"status": "ok", "app": "MedAI"}
