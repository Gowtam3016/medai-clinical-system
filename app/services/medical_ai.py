"""
Medical AI — Enhanced medicine suggestion engine and risk analysis service.
Rule-based with symptom/diagnosis keyword matching + chronic_conditions parsing + trend forecasting.
"""
from typing import List
from sqlalchemy.orm import Session
from app.models import Patient, MedicalHistory, Prescription, PrescriptionItem, MedicineDB
from app.schemas import MedicineSuggestion, RiskFactor, RiskAnalysis, SuggestionResponse


# ─── Medicine Suggestion Engine ──────────────────────────────────────────────

def get_medicine_suggestions(db: Session, patient_id: int, symptoms: str, diagnosis: str) -> SuggestionResponse:
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        return SuggestionResponse(patient_id=patient_id, symptoms=symptoms, diagnosis=diagnosis, suggestions=[], warnings=["Patient not found"])

    keywords = set()
    for token in (symptoms + "," + diagnosis).lower().split(","):
        t = token.strip()
        if t:
            keywords.add(t)

    allergies = [a.strip().lower() for a in (patient.allergies or "").split(",") if a.strip()]
    current_meds = [m.strip().lower() for m in (patient.current_medications or "").split(",") if m.strip()]

    all_medicines = db.query(MedicineDB).all()
    suggestions = []
    global_warnings = []

    for med in all_medicines:
        indications = [i.strip().lower() for i in (med.indications or "").split(",") if i.strip()]
        contraindications = [c.strip().lower() for c in (med.contraindications or "").split(",") if c.strip()]

        match_score = 0.0
        match_reasons = []

        for kw in keywords:
            for ind in indications:
                if kw in ind or ind in kw:
                    match_score += 1.0
                    match_reasons.append(f"indicated for '{ind}'")
                    break

        if match_score == 0:
            continue

        confidence = min(match_score / max(len(keywords), 1), 1.0)
        item_warnings = []
        skip = False

        for ci in contraindications:
            if patient.diabetes and "diabetes" in ci:
                item_warnings.append(f"Caution: {med.name} — contraindicated with diabetes")
            if patient.hypertension and "hypertension" in ci:
                item_warnings.append(f"Caution: {med.name} — caution with hypertension")
            if patient.kidney_disease and "renal" in ci:
                item_warnings.append(f"Caution: {med.name} — renal impairment (dose adjust)")
                confidence *= 0.7
            if patient.liver_disease and ("liver" in ci or "hepat" in ci):
                item_warnings.append(f"Caution: {med.name} — hepatic impairment caution")
                confidence *= 0.7
            if patient.heart_disease and ("cardiac" in ci or "heart" in ci):
                item_warnings.append(f"Caution: {med.name} — cardiac caution")
                confidence *= 0.8
            if patient.age < 18 and ("age<18" in ci or "age <18" in ci or "children" in ci):
                item_warnings.append(f"Caution: {med.name} — not recommended under 18")
                confidence *= 0.6
            if patient.age >= 65 and med.requires_monitoring:
                item_warnings.append(f"Note: {med.name} — requires close monitoring in elderly")
                confidence *= 0.9

        # Allergy check
        for allergy in allergies:
            med_name_l = med.name.lower()
            generic_l = (med.generic_name or "").lower()
            if allergy and (allergy in med_name_l or allergy in generic_l or
                            med_name_l in allergy or generic_l in allergy):
                item_warnings.insert(0, f"ALLERGY ALERT: Patient allergic to {allergy} — DO NOT prescribe {med.name}")
                confidence = 0.0
                skip = True

        # Drug interaction check
        interactions = [i.strip().lower() for i in (med.interactions or "").split(",") if i.strip()]
        for cur in current_meds:
            for inter in interactions:
                if cur and len(cur) > 3 and (cur in inter or inter in cur):
                    item_warnings.append(f"Drug interaction: {med.name} + {cur.title()}")
                    confidence *= 0.6

        global_warnings.extend([w for w in item_warnings if "ALLERGY" in w or "interaction" in w])

        suggestions.append(MedicineSuggestion(
            medicine_name=med.name,
            generic_name=med.generic_name,
            drug_class=med.drug_class,
            standard_dosage=med.standard_dosage,
            standard_frequency=med.standard_frequency,
            standard_duration=med.standard_duration,
            match_reason="; ".join(set(match_reasons))[:150],
            warnings=item_warnings,
            confidence=round(max(confidence, 0.0), 2),
        ))

    suggestions.sort(key=lambda s: s.confidence, reverse=True)
    return SuggestionResponse(
        patient_id=patient_id,
        symptoms=symptoms,
        diagnosis=diagnosis,
        suggestions=suggestions[:10],
        warnings=list(dict.fromkeys(global_warnings)),
    )


# ─── Risk Analysis Engine ─────────────────────────────────────────────────────

# Condition keywords mapped to risk score contributions
CONDITION_RISK_MAP = {
    # Cardiovascular
    "atrial fibrillation": ("Atrial Fibrillation", 35, "critical", "cardio", "Anticoagulation review; stroke risk assessment"),
    "coronary artery disease": ("Coronary Artery Disease", 40, "critical", "cardio", "Cardiology follow-up; antiplatelet + statin therapy"),
    "heart failure": ("Heart Failure", 40, "critical", "cardio", "Fluid restriction; daily weight monitoring; cardiology review"),
    "stroke": ("History of Stroke", 35, "critical", "cardio", "Antiplatelet/anticoagulation; BP tight control"),
    "peripheral artery disease": ("Peripheral Artery Disease", 25, "high", "cardio", "Ankle-brachial index check; vascular surgery consult"),
    "cardiomyopathy": ("Cardiomyopathy", 35, "critical", "cardio", "Cardiology follow-up; echo monitoring"),
    # Metabolic
    "type 2 diabetes": ("Type 2 Diabetes", 35, "high", "metabolic", "HbA1c target <7%; monitor every 3 months"),
    "type 1 diabetes": ("Type 1 Diabetes", 35, "high", "metabolic", "Intensive glucose monitoring; endocrinology review"),
    "obesity": ("Obesity", 20, "moderate", "metabolic", "Lifestyle modification; dietitian referral"),
    "metabolic syndrome": ("Metabolic Syndrome", 25, "high", "metabolic", "Comprehensive lifestyle intervention; CV risk reduction"),
    "hyperlipidemia": ("Hyperlipidemia", 20, "moderate", "metabolic", "LDL target <70mg/dL for high-risk; statin therapy"),
    "hypothyroidism": ("Hypothyroidism", 10, "low", "metabolic", "TSH monitoring every 6 months"),
    "hyperthyroidism": ("Hyperthyroidism", 15, "moderate", "metabolic", "Thyroid function monitoring; cardiology for AF risk"),
    # Renal/Hepatic
    "chronic kidney disease": ("Chronic Kidney Disease", 40, "critical", "renal", "Avoid NSAIDs; nephrology referral; eGFR monitoring"),
    "ckd": ("Chronic Kidney Disease", 40, "critical", "renal", "Avoid NSAIDs; nephrology referral; eGFR monitoring"),
    "end stage renal": ("ESRD", 50, "critical", "renal", "Dialysis planning; nephrology intensive care"),
    "liver cirrhosis": ("Liver Cirrhosis", 40, "critical", "renal", "Hepatology referral; avoid hepatotoxic drugs; LFT monitoring"),
    "hepatitis": ("Hepatitis", 25, "high", "renal", "LFT monitoring; antivirals review; hepatology consult"),
    "nash": ("NASH/NAFLD", 20, "moderate", "renal", "LFT monitoring; weight management"),
    # Respiratory
    "copd": ("COPD", 20, "moderate", "cardio", "Pulmonology review; avoid smoking; inhaler technique check"),
    "asthma": ("Asthma", 10, "low", "cardio", "Asthma action plan; avoid triggers; peak flow monitoring"),
    "pulmonary hypertension": ("Pulmonary Hypertension", 35, "critical", "cardio", "Pulmonology + cardiology co-management"),
    # Neurological
    "epilepsy": ("Epilepsy", 15, "moderate", "cardio", "Avoid seizure-threshold-lowering drugs; driving restrictions review"),
    "parkinson": ("Parkinson's Disease", 20, "moderate", "cardio", "Fall risk assessment; movement disorder specialist"),
    "alzheimer": ("Alzheimer's Disease", 15, "moderate", "cardio", "Dementia care planning; caregiver support"),
    "multiple sclerosis": ("Multiple Sclerosis", 20, "moderate", "cardio", "Neurology follow-up; disease-modifying therapy review"),
    "dementia": ("Dementia", 15, "moderate", "cardio", "Cognitive review; safe environment assessment"),
    # Oncology
    "cancer": ("Active/History of Cancer", 30, "high", "metabolic", "Oncology follow-up; comprehensive medication review"),
    "lymphoma": ("Lymphoma", 30, "high", "metabolic", "Oncology review; immunosuppression caution"),
    "leukemia": ("Leukemia", 35, "critical", "metabolic", "Haematology intensive follow-up"),
    # Immunological
    "rheumatoid arthritis": ("Rheumatoid Arthritis", 15, "moderate", "metabolic", "Monitor DMARDs; infection vigilance; LFT/CBC monitoring"),
    "lupus": ("Systemic Lupus", 25, "high", "renal", "Renal function; antimalarial therapy; sun protection"),
    "hiv": ("HIV/AIDS", 25, "high", "metabolic", "ART adherence; opportunistic infection prophylaxis"),
    "tuberculosis": ("Tuberculosis", 20, "high", "renal", "LFT monitoring during therapy; contact tracing"),
    # Psychiatric (increased drug interaction risk)
    "schizophrenia": ("Schizophrenia", 15, "moderate", "metabolic", "Metabolic monitoring; drug interaction screening"),
    "bipolar": ("Bipolar Disorder", 15, "moderate", "metabolic", "Lithium levels; thyroid/renal monitoring"),
    "depression": ("Major Depression", 10, "low", "metabolic", "Regular psychiatric review; suicide risk assessment"),
    # GI
    "ulcerative colitis": ("Ulcerative Colitis", 15, "moderate", "renal", "Gastroenterology review; dysplasia surveillance"),
    "crohn": ("Crohn's Disease", 15, "moderate", "renal", "Gastroenterology review; nutritional support"),
    # Other
    "gout": ("Gout", 10, "low", "metabolic", "Uric acid target <6mg/dL; hydration; allopurinol review"),
    "osteoporosis": ("Osteoporosis", 10, "low", "metabolic", "DEXA scan; calcium + vit D; fall prevention"),
    "anemia": ("Anaemia", 10, "low", "metabolic", "Iron studies; B12/folate; bone marrow if severe"),
    "psoriasis": ("Psoriasis", 8, "low", "metabolic", "Dermatology review; screen for psoriatic arthritis"),
}


def _parse_chronic_conditions(condition_str: str):
    """Extract risk factors from free-text chronic_conditions field."""
    results = []
    seen_categories = set()
    text = (condition_str or "").lower()
    for keyword, (label, score, level, category, rec) in CONDITION_RISK_MAP.items():
        if keyword in text:
            key = label  # deduplicate by label
            if key not in seen_categories:
                seen_categories.add(key)
                results.append((label, score, level, category, rec))
    return results


def _analyze_visit_trends(visits: list) -> dict:
    """Compute trend data from ordered visit history (newest first)."""
    trends = {}
    if len(visits) < 2:
        return trends

    # BP trend
    bp_vals = [(v.vital_bp_systolic, v.vital_bp_diastolic, v.visit_date)
               for v in visits if v.vital_bp_systolic and v.vital_bp_diastolic]
    if len(bp_vals) >= 2:
        latest_s, latest_d, _ = bp_vals[0]
        oldest_s, oldest_d, _ = bp_vals[-1]
        delta_s = latest_s - oldest_s
        delta_d = latest_d - oldest_d
        direction = "improving" if delta_s < -5 else "worsening" if delta_s > 5 else "stable"
        trends["bp"] = {
            "latest": f"{latest_s}/{latest_d}",
            "previous": f"{oldest_s}/{oldest_d}",
            "delta_systolic": delta_s,
            "direction": direction,
        }

    # Weight trend
    weight_vals = [(v.vital_weight, v.visit_date) for v in visits if v.vital_weight]
    if len(weight_vals) >= 2:
        delta_w = round(weight_vals[0][0] - weight_vals[-1][0], 1)
        trends["weight"] = {
            "latest": weight_vals[0][0],
            "previous": weight_vals[-1][0],
            "delta": delta_w,
            "direction": "increasing" if delta_w > 1 else "decreasing" if delta_w < -1 else "stable",
        }

    # Heart rate trend
    hr_vals = [(v.vital_heart_rate, v.visit_date) for v in visits if v.vital_heart_rate]
    if len(hr_vals) >= 2:
        delta_hr = hr_vals[0][0] - hr_vals[-1][0]
        trends["heart_rate"] = {
            "latest": hr_vals[0][0],
            "previous": hr_vals[-1][0],
            "delta": delta_hr,
            "direction": "increasing" if delta_hr > 5 else "decreasing" if delta_hr < -5 else "stable",
        }

    # SpO2 trend
    spo2_vals = [(v.vital_spo2, v.visit_date) for v in visits if v.vital_spo2]
    if len(spo2_vals) >= 2:
        delta_o2 = round(spo2_vals[0][0] - spo2_vals[-1][0], 1)
        trends["spo2"] = {
            "latest": spo2_vals[0][0],
            "previous": spo2_vals[-1][0],
            "delta": delta_o2,
            "direction": "improving" if delta_o2 > 0.5 else "worsening" if delta_o2 < -0.5 else "stable",
        }

    return trends


def compute_risk_analysis(db: Session, patient_id: int) -> RiskAnalysis:
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        return None

    factors: List[RiskFactor] = []
    recommendations: List[str] = []
    drug_interactions: List[str] = []
    allergy_risks: List[str] = []

    cardio_score = 0.0
    metabolic_score = 0.0
    renal_score = 0.0

    # ── Age-based risk ───────────────────────────────────
    if patient.age >= 75:
        cardio_score += 30
        factors.append(RiskFactor(factor="Age ≥ 75 (Very Elderly)", score=30, level="high",
                                  detail="Advanced age — polypharmacy caution, fall risk, organ reserve reduced"))
        recommendations.append("Comprehensive geriatric assessment; review polypharmacy")
    elif patient.age >= 65:
        cardio_score += 20
        factors.append(RiskFactor(factor="Age 65–74 (Elderly)", score=20, level="moderate",
                                  detail="Elderly — increased susceptibility to adverse drug effects"))
        recommendations.append("Annual frailty assessment; medication review")
    elif patient.age >= 50:
        cardio_score += 8
        factors.append(RiskFactor(factor="Age 50–64 (Middle Age)", score=8, level="low",
                                  detail="Routine screening for cardiovascular and metabolic risk"))

    # ── Boolean flag risks ───────────────────────────────
    if patient.hypertension:
        cardio_score += 30
        factors.append(RiskFactor(factor="Hypertension", score=30, level="high",
                                  detail="Elevated BP significantly increases stroke, MI, and renal failure risk"))
        recommendations.append("Monitor blood pressure daily; target <130/80 mmHg")

    if patient.heart_disease:
        cardio_score += 40
        factors.append(RiskFactor(factor="Pre-existing Heart Disease", score=40, level="critical",
                                  detail="Prior cardiac event — high re-event risk; intensive secondary prevention"))
        recommendations.append("Cardiology follow-up every 3 months; dual antiplatelet + statin")

    if patient.diabetes:
        metabolic_score += 35
        factors.append(RiskFactor(factor="Diabetes Mellitus", score=35, level="high",
                                  detail="Diabetes accelerates organ damage — retinopathy, nephropathy, neuropathy, CVD"))
        recommendations.append("HbA1c target <7%; monitor every 3 months; foot and eye exams annually")

    if patient.kidney_disease:
        renal_score += 40
        factors.append(RiskFactor(factor="Chronic Kidney Disease", score=40, level="critical",
                                  detail="CKD requires dose adjustment for most medications; CV risk elevated 10-20x"))
        recommendations.append("Avoid NSAIDs and nephrotoxic drugs; nephrology referral; eGFR every 3 months")

    if patient.liver_disease:
        renal_score += 35
        factors.append(RiskFactor(factor="Liver Disease", score=35, level="high",
                                  detail="Hepatic impairment alters drug metabolism; increased bleeding risk"))
        recommendations.append("Avoid hepatotoxic drugs; check LFTs every 3 months; hepatology review")

    if patient.smoking:
        cardio_score += 20
        factors.append(RiskFactor(factor="Active Smoker", score=20, level="high",
                                  detail="Smoking doubles cardiovascular risk; lung cancer risk 15-25x higher"))
        recommendations.append("Smoking cessation program — NRT or Varenicline; CVD risk reduction")

    if patient.alcohol:
        cardio_score += 10
        factors.append(RiskFactor(factor="Alcohol Use", score=10, level="moderate",
                                  detail="Excessive alcohol raises BP, cardiac arrhythmia risk, and hepatotoxicity"))
        recommendations.append("Alcohol reduction counselling; liver function monitoring")

    # ── Chronic conditions text parsing ──────────────────
    extra_conditions = _parse_chronic_conditions(patient.chronic_conditions)
    for label, score, level, category, rec in extra_conditions:
        # Skip if already captured by boolean flags
        skip_labels = {"Chronic Kidney Disease", "Liver Cirrhosis", "Type 2 Diabetes",
                       "Type 1 Diabetes", "Pre-existing Heart Disease"}
        if label in skip_labels:
            continue
        factors.append(RiskFactor(factor=label, score=float(score), level=level,
                                  detail=f"Documented condition: {label}"))
        if category == "cardio":
            cardio_score += score
        elif category == "metabolic":
            metabolic_score += score
        else:
            renal_score += score
        if rec and rec not in recommendations:
            recommendations.append(rec)

    # Metabolic syndrome heuristic
    if patient.age > 40 and patient.diabetes and patient.hypertension:
        metabolic_score += 15
        factors.append(RiskFactor(factor="Metabolic Syndrome (Heuristic)", score=15, level="moderate",
                                  detail="Co-occurrence of diabetes + hypertension suggests metabolic syndrome"))

    # ── Visit history trends ─────────────────────────────
    visits = (db.query(MedicalHistory)
              .filter(MedicalHistory.patient_id == patient_id)
              .order_by(MedicalHistory.visit_date.desc()).all())

    trends = _analyze_visit_trends(visits)

    # Apply trend modifiers to risk
    if "bp" in trends:
        t = trends["bp"]
        if t["direction"] == "worsening":
            cardio_score += 10
            factors.append(RiskFactor(factor="BP Worsening Trend", score=10, level="moderate",
                                      detail=f"BP increasing: {t['previous']} → {t['latest']} (+{t['delta_systolic']}mmHg systolic)"))
            recommendations.append(f"BP trending up ({t['latest']}mmHg) — review antihypertensive regimen")
        elif t["direction"] == "improving":
            cardio_score = max(0, cardio_score - 5)
            factors.append(RiskFactor(factor="BP Improving Trend", score=0, level="low",
                                      detail=f"BP improving: {t['previous']} → {t['latest']} — treatment effective"))

    if "spo2" in trends:
        t = trends["spo2"]
        if t["direction"] == "worsening":
            cardio_score += 8
            factors.append(RiskFactor(factor="SpO2 Declining Trend", score=8, level="moderate",
                                      detail=f"Oxygen saturation declining: {t['previous']}% → {t['latest']}%"))
            recommendations.append("SpO2 declining — pulmonology review; assess for respiratory failure")

    if "weight" in trends:
        t = trends["weight"]
        if t["direction"] == "increasing" and t["delta"] > 3:
            metabolic_score += 8
            factors.append(RiskFactor(factor="Weight Gain Trend", score=8, level="moderate",
                                      detail=f"Weight increasing: {t['previous']}kg → {t['latest']}kg (+{t['delta']}kg)"))
            recommendations.append("Significant weight gain — dietary review; screen for fluid retention")
        elif t["direction"] == "decreasing" and t["delta"] < -5:
            metabolic_score += 5
            factors.append(RiskFactor(factor="Unexplained Weight Loss", score=5, level="moderate",
                                      detail=f"Significant weight loss: {t['previous']}kg → {t['latest']}kg ({t['delta']}kg)"))
            recommendations.append("Unexplained weight loss — screen for malignancy, malnutrition")

    # ── Drug interaction analysis ─────────────────────────
    current_meds = [m.strip().lower() for m in (patient.current_medications or "").split(",") if m.strip()]
    if len(current_meds) >= 5:
        drug_interactions.append(f"Polypharmacy alert: {len(current_meds)} concurrent medications — review for interactions")
        recommendations.append("Polypharmacy risk — pharmacist-led medication reconciliation recommended")

    all_db_meds = db.query(MedicineDB).all()
    for med in all_db_meds:
        med_name_lower = med.name.lower()
        # Check if any current med matches this DB entry (fuzzy)
        matched = any(med_name_lower in cm or cm in med_name_lower for cm in current_meds if len(cm) > 4)
        if matched:
            interactions = [i.strip().lower() for i in (med.interactions or "").split(",") if i.strip()]
            for other_med in current_meds:
                for inter in interactions:
                    if inter and len(inter) > 4 and (other_med in inter or inter in other_med):
                        msg = f"{med.name} + {other_med.title()}: potential interaction"
                        if msg not in drug_interactions:
                            drug_interactions.append(msg)

    # ── Allergy risks ────────────────────────────────────
    allergies = [a.strip() for a in (patient.allergies or "").split(",") if a.strip()]
    for allergy in allergies:
        allergy_risks.append(f"Known allergy to {allergy} — verify before prescribing related compounds")

    # ── Overall score ─────────────────────────────────────
    overall = min((cardio_score * 0.4 + metabolic_score * 0.35 + renal_score * 0.25), 100)
    if drug_interactions:
        overall = min(overall + 3 * len([d for d in drug_interactions if "Polypharmacy" not in d]), 100)

    if overall >= 70:
        level = "critical"
        recommendations.insert(0, "URGENT: Multi-disciplinary team review required within 1 week")
    elif overall >= 50:
        level = "high"
        recommendations.insert(0, "Schedule specialist consultations within 2 weeks")
    elif overall >= 25:
        level = "moderate"
        recommendations.insert(0, "Regular monitoring — 3-month follow-up recommended")
    else:
        level = "low"
        recommendations.insert(0, "Routine annual health check sufficient")

    if not factors:
        factors.append(RiskFactor(factor="No major risk factors identified", score=0, level="low",
                                  detail="Patient appears to be in good health based on available data"))

    return RiskAnalysis(
        patient_id=patient_id,
        patient_name=patient.full_name,
        overall_score=round(overall, 1),
        overall_level=level,
        cardiovascular_score=round(min(cardio_score, 100), 1),
        metabolic_score=round(min(metabolic_score, 100), 1),
        renal_score=round(min(renal_score, 100), 1),
        factors=factors,
        drug_interactions=drug_interactions,
        allergy_risks=allergy_risks,
        recommendations=list(dict.fromkeys(recommendations)),
    )
