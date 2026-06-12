"""
MedAI Comprehensive Seed Script
Generates: 100+ patients, 100+ medicines, 300+ history records, 200+ prescriptions
Run: .venv\Scripts\python seed_data.py
"""
import sys, os, random
from datetime import datetime, timedelta
sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal, engine, Base
from app import models

random.seed(42)

# ── Drop & Recreate ─────────────────────────────────────────────────────
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
db = SessionLocal()

# ═══════════════════════════════════════════════════════════════════════
# 1. MEDICINES — 120 drugs across all categories
# ═══════════════════════════════════════════════════════════════════════
medicines = [
  # ANTIBIOTICS
  ("Amoxicillin","Amoxicillin trihydrate","Penicillin","bacterial infection,strep throat,pneumonia,ear infection,UTI,sinusitis","penicillin allergy","nausea,diarrhea,rash","warfarin,methotrexate","500mg","3x daily","7-10 days",False,"Antibiotic"),
  ("Azithromycin","Azithromycin dihydrate","Macrolide","respiratory infection,pneumonia,bronchitis,sinusitis,chlamydia","liver disease,cardiac","nausea,diarrhea,QT prolongation","warfarin,digoxin","500mg day1 then 250mg","once daily","5 days",False,"Antibiotic"),
  ("Ciprofloxacin","Ciprofloxacin HCl","Fluoroquinolone","UTI,respiratory infection,typhoid,gastroenteritis,bone infection","pregnancy,age<18,renal","tendon rupture,nausea,dizziness","antacids,warfarin,NSAIDs","500mg","twice daily","7-14 days",False,"Antibiotic"),
  ("Metronidazole","Metronidazole","Nitroimidazole","anaerobic infection,H pylori,giardia,amoebiasis,dental infection","alcohol,liver disease,pregnancy T1","metallic taste,nausea,neuropathy","alcohol,warfarin,lithium","400mg","3x daily","7 days",False,"Antibiotic"),
  ("Doxycycline","Doxycycline hyclate","Tetracycline","chest infection,Lyme disease,malaria prophylaxis,acne,chlamydia","pregnancy,age<8,liver disease","photosensitivity,nausea,esophagitis","antacids,iron,warfarin","100mg","twice daily","7-21 days",False,"Antibiotic"),
  ("Clindamycin","Clindamycin HCl","Lincosamide","skin infection,dental infection,bone infection,anaerobic","C. difficile colitis risk","pseudomembranous colitis,diarrhea","warfarin,neuromuscular blockers","300mg","3-4x daily","7-10 days",False,"Antibiotic"),
  ("Cefuroxime","Cefuroxime axetil","2nd gen Cephalosporin","UTI,respiratory infection,otitis media,skin infection","penicillin allergy","nausea,diarrhea,headache","aminoglycosides,warfarin","500mg","twice daily","7-10 days",False,"Antibiotic"),
  ("Ceftriaxone","Ceftriaxone sodium","3rd gen Cephalosporin","severe infection,meningitis,pneumonia,sepsis","penicillin allergy,hyperbilirubinemia","diarrhea,rash,injection pain","calcium-containing IV solutions","1-2g","once daily IV","7-14 days",True,"Antibiotic"),
  ("Vancomycin","Vancomycin HCl","Glycopeptide","MRSA,C. difficile,severe gram-positive infection","renal","red man syndrome,nephrotoxicity,ototoxicity","aminoglycosides,NSAIDs","15-20mg/kg","every 8-12h IV","7-21 days",True,"Antibiotic"),
  ("Linezolid","Linezolid","Oxazolidinone","MRSA,VRE,resistant infections","MAOIs,serotonin syndrome risk","myelosuppression,serotonin syndrome,neuropathy","SSRIs,MAOIs,adrenergic agents","600mg","twice daily","14-28 days",True,"Antibiotic"),
  ("Nitrofurantoin","Nitrofurantoin","Nitrofuran","uncomplicated UTI","renal,pregnancy at term,G6PD","pulmonary toxicity,hepatotoxicity,nausea","antacids,probenecid","100mg","twice daily","5-7 days",False,"Antibiotic"),
  ("Trimethoprim-Sulfamethoxazole","Co-trimoxazole","Sulfonamide","UTI,PCP,MRSA skin infection,toxoplasmosis","sulfa allergy,renal,pregnancy","Stevens-Johnson syndrome,bone marrow suppression","warfarin,methotrexate","160/800mg","twice daily","3-14 days",False,"Antibiotic"),
  # ANTIHYPERTENSIVES
  ("Amlodipine","Amlodipine besylate","Calcium Channel Blocker","hypertension,angina,cardiovascular","severe aortic stenosis","peripheral edema,flushing,headache","simvastatin,cyclosporine","5-10mg","once daily","long-term",True,"Cardiovascular"),
  ("Enalapril","Enalapril maleate","ACE Inhibitor","hypertension,heart failure,diabetic nephropathy","pregnancy,bilateral RAS,angioedema","dry cough,hyperkalemia,hypotension","NSAIDs,potassium,lithium","5-10mg","once-twice daily","long-term",True,"Cardiovascular"),
  ("Losartan","Losartan potassium","ARB","hypertension,heart failure,diabetic nephropathy","pregnancy,renal","dizziness,hyperkalemia","NSAIDs,potassium,ACEi","50-100mg","once daily","long-term",True,"Cardiovascular"),
  ("Telmisartan","Telmisartan","ARB","hypertension,cardiovascular risk reduction","pregnancy,biliary obstruction","hypotension,hyperkalemia,dizziness","lithium,digoxin,potassium","40-80mg","once daily","long-term",True,"Cardiovascular"),
  ("Metoprolol","Metoprolol succinate","Beta Blocker","hypertension,angina,heart failure,arrhythmia","bradycardia,asthma,heart block","fatigue,bradycardia,cold extremities","verapamil,clonidine,antidiabetics","25-100mg","once daily","long-term",True,"Cardiovascular"),
  ("Carvedilol","Carvedilol","Alpha-Beta Blocker","heart failure,hypertension,post-MI","asthma,COPD,bradycardia","hypotension,fatigue,dizziness,bradycardia","digoxin,rifampin,MAOIs","3.125-25mg","twice daily","long-term",True,"Cardiovascular"),
  ("Bisoprolol","Bisoprolol fumarate","Cardioselective Beta Blocker","hypertension,heart failure,angina","bradycardia,severe asthma","fatigue,bradycardia,cold hands","verapamil,clonidine","5-10mg","once daily","long-term",True,"Cardiovascular"),
  ("Hydrochlorothiazide","HCTZ","Thiazide Diuretic","hypertension,edema","renal failure,gout","hyponatremia,hypokalemia,gout","lithium,NSAIDs,digoxin","12.5-25mg","once daily","long-term",True,"Cardiovascular"),
  ("Furosemide","Furosemide","Loop Diuretic","edema,heart failure,hypertension,renal failure","anuria,sulfa allergy","dehydration,electrolyte imbalance,ototoxicity","digoxin,lithium,aminoglycosides","20-80mg","once-twice daily","as needed",True,"Cardiovascular"),
  ("Spironolactone","Spironolactone","Potassium-sparing Diuretic","heart failure,edema,hypertension,hyperaldosteronism","hyperkalemia,renal","hyperkalemia,gynecomastia,menstrual irregularity","ACEi,ARBs,potassium","25-50mg","once daily","long-term",True,"Cardiovascular"),
  ("Nifedipine","Nifedipine","Calcium Channel Blocker","hypertension,angina,Raynaud's","cardiac shock","reflex tachycardia,flushing,peripheral edema","beta blockers,grapefruit juice","30-60mg","once daily SR","long-term",True,"Cardiovascular"),
  ("Ramipril","Ramipril","ACE Inhibitor","hypertension,heart failure,post-MI,diabetic nephropathy","pregnancy,angioedema","dry cough,hyperkalemia,renal impairment","NSAIDs,potassium,lithium","2.5-10mg","once-twice daily","long-term",True,"Cardiovascular"),
  ("Valsartan","Valsartan","ARB","hypertension,heart failure,post-MI","pregnancy,liver disease","hypotension,hyperkalemia,dizziness","potassium,NSAIDs,lithium","80-320mg","once daily","long-term",True,"Cardiovascular"),
  # ANTIDIABETICS
  ("Metformin","Metformin HCl","Biguanide","type 2 diabetes,insulin resistance,PCOS","renal,liver disease,heart failure","GI upset,lactic acidosis,B12 deficiency","alcohol,contrast dye,cimetidine","500-1000mg","twice daily with meals","long-term",True,"Antidiabetic"),
  ("Glimepiride","Glimepiride","Sulfonylurea","type 2 diabetes,hyperglycemia","T1DM,renal,liver,sulfa allergy","hypoglycemia,weight gain","NSAIDs,warfarin,alcohol,beta blockers","1-4mg","once daily at breakfast","long-term",True,"Antidiabetic"),
  ("Glibenclamide","Glibenclamide","Sulfonylurea","type 2 diabetes","T1DM,elderly,renal","prolonged hypoglycemia,weight gain","NSAIDs,alcohol,beta blockers","2.5-10mg","once-twice daily","long-term",True,"Antidiabetic"),
  ("Sitagliptin","Sitagliptin phosphate","DPP-4 Inhibitor","type 2 diabetes","T1DM,pancreatitis history","pancreatitis,nasopharyngitis,UTI","digoxin","100mg","once daily","long-term",True,"Antidiabetic"),
  ("Empagliflozin","Empagliflozin","SGLT2 Inhibitor","type 2 diabetes,heart failure,CKD","T1DM,renal,recurrent UTI","genital mycosis,UTI,DKA,polyuria","diuretics","10-25mg","once daily","long-term",True,"Antidiabetic"),
  ("Dapagliflozin","Dapagliflozin","SGLT2 Inhibitor","type 2 diabetes,heart failure,CKD","T1DM,renal","genital infection,UTI,volume depletion","diuretics,insulin","10mg","once daily","long-term",True,"Antidiabetic"),
  ("Liraglutide","Liraglutide","GLP-1 Agonist","type 2 diabetes,obesity,cardiovascular risk","MTC history,pancreatitis","nausea,vomiting,pancreatitis","oral medications","0.6-1.8mg SC","once daily","long-term",True,"Antidiabetic"),
  ("Insulin Glargine","Insulin glargine","Long-acting Insulin","type 1 diabetes,type 2 diabetes","hypoglycemia","hypoglycemia,injection site reaction","beta blockers,corticosteroids","10-40 units SC","once daily at bedtime","long-term",True,"Antidiabetic"),
  ("Insulin Lispro","Insulin lispro","Rapid-acting Insulin","type 1 diabetes,type 2 diabetes,prandial coverage","hypoglycemia","hypoglycemia,injection site","corticosteroids,diuretics","4-15 units SC","with meals","long-term",True,"Antidiabetic"),
  ("Pioglitazone","Pioglitazone HCl","Thiazolidinedione","type 2 diabetes","heart failure,bladder cancer,liver","edema,weight gain,bone fracture","gemfibrozil,rifampin","15-30mg","once daily","long-term",True,"Antidiabetic"),
  # ANALGESICS / NSAIDS
  ("Paracetamol","Acetaminophen","Analgesic/Antipyretic","pain,fever,headache,osteoarthritis,flu","liver disease,alcohol","hepatotoxicity (overdose),rash","warfarin,alcohol,INH","500-1000mg","every 4-6h PRN","short-term",False,"Analgesic"),
  ("Ibuprofen","Ibuprofen","NSAID","pain,inflammation,fever,arthritis,dysmenorrhea","renal,peptic ulcer,heart failure,pregnancy T3","GI bleeding,renal impairment,cardiovascular risk","warfarin,ACEi,corticosteroids","400-600mg","3x daily with food","short-term",False,"NSAID"),
  ("Diclofenac","Diclofenac sodium","NSAID","arthritis,pain,gout,post-op pain","renal,peptic ulcer,cardiac","hepatotoxicity,GI upset,cardiovascular risk","warfarin,lithium,methotrexate","50mg","2-3x daily","short-term",False,"NSAID"),
  ("Naproxen","Naproxen sodium","NSAID","pain,arthritis,menstrual pain,gout","peptic ulcer,renal,cardiac","GI bleeding,renal impairment,edema","warfarin,lithium,ACEi","250-500mg","twice daily with food","short-term",False,"NSAID"),
  ("Celecoxib","Celecoxib","COX-2 Inhibitor","arthritis,pain,dysmenorrhea","sulfa allergy,cardiac disease,peptic ulcer","cardiovascular risk,hypertension,renal","warfarin,ACEi,fluconazole","100-200mg","once-twice daily","short-term",True,"NSAID"),
  ("Tramadol","Tramadol HCl","Opioid Analgesic","moderate-severe pain,neuropathic pain","seizure disorder,MAOIs,substance abuse","nausea,dizziness,seizures,dependence","MAOIs,SSRIs,CNS depressants","50-100mg","every 4-6h PRN","short-term",True,"Analgesic"),
  ("Morphine","Morphine sulfate","Opioid Analgesic","severe pain,cancer pain,post-op pain","respiratory depression,paralytic ileus","respiratory depression,constipation,dependence","MAOIs,CNS depressants,benzodiazepines","5-15mg","every 4h PRN","short-term",True,"Analgesic"),
  ("Gabapentin","Gabapentin","Anticonvulsant/Neuropathic","neuropathic pain,epilepsy,fibromyalgia,restless legs","renal","dizziness,somnolence,edema,weight gain","antacids,alcohol,opioids","300-1200mg","3x daily","long-term",True,"Neuropathic"),
  ("Pregabalin","Pregabalin","Anticonvulsant/Neuropathic","neuropathic pain,fibromyalgia,epilepsy,anxiety","renal","dizziness,somnolence,weight gain","alcohol,CNS depressants","75-300mg","twice daily","long-term",True,"Neuropathic"),
  # CARDIOVASCULAR
  ("Atorvastatin","Atorvastatin calcium","Statin","high cholesterol,hyperlipidemia,cardiovascular prevention","liver disease,pregnancy","myopathy,hepatotoxicity,rhabdomyolysis","cyclosporine,gemfibrozil,antifungals","10-40mg","once daily at night","long-term",True,"Cardiovascular"),
  ("Rosuvastatin","Rosuvastatin calcium","Statin","hyperlipidemia,cardiovascular prevention","liver disease,pregnancy,Asian patients at high dose","myopathy,hepatotoxicity","niacin,antifungals,cyclosporine","5-20mg","once daily","long-term",True,"Cardiovascular"),
  ("Simvastatin","Simvastatin","Statin","hyperlipidemia,cardiovascular prevention","liver disease,pregnancy","myopathy,hepatotoxicity","amlodipine,amiodarone,antifungals","10-40mg","once daily at night","long-term",True,"Cardiovascular"),
  ("Aspirin","Acetylsalicylic acid","Antiplatelet/NSAID","cardiovascular prevention,antiplatelet,fever,pain","active bleeding,peptic ulcer,children,gout","GI bleeding,tinnitus,Reye syndrome","warfarin,NSAIDs,methotrexate","75-325mg","once daily","long-term",True,"Cardiovascular"),
  ("Clopidogrel","Clopidogrel bisulfate","Antiplatelet","ACS,stent,stroke prevention,peripheral artery disease","active bleeding,liver","bleeding,TTP","omeprazole,NSAIDs,warfarin","75mg","once daily","long-term",True,"Cardiovascular"),
  ("Warfarin","Warfarin sodium","Anticoagulant","DVT,PE,AF,mechanical heart valves","active bleeding,pregnancy","bleeding,skin necrosis","NSAIDs,antibiotics,many interactions","2-10mg","once daily adjusted","long-term",True,"Cardiovascular"),
  ("Rivaroxaban","Rivaroxaban","NOAC","DVT,PE,AF,stroke prevention","severe renal,active bleeding,pregnancy","bleeding","NSAIDs,antifungals,antivirals","10-20mg","once daily with food","long-term",True,"Cardiovascular"),
  ("Apixaban","Apixaban","NOAC","DVT,PE,AF,stroke prevention","severe renal,active bleeding","bleeding","NSAIDs,antifungals,rifampin","2.5-5mg","twice daily","long-term",True,"Cardiovascular"),
  ("Digoxin","Digoxin","Cardiac Glycoside","heart failure,atrial fibrillation,atrial flutter","bradycardia,heart block,WPW","digitalis toxicity,nausea,arrhythmia","amiodarone,verapamil,quinidine,diuretics","0.0625-0.25mg","once daily","long-term",True,"Cardiovascular"),
  ("Amiodarone","Amiodarone HCl","Antiarrhythmic","ventricular arrhythmia,AF,cardiac arrest","thyroid disease,severe respiratory","pulmonary toxicity,thyroid dysfunction,photosensitivity","warfarin,digoxin,statins,many","100-200mg","once daily","long-term",True,"Cardiovascular"),
  ("Ivabradine","Ivabradine","If-channel Blocker","heart failure,sinus tachycardia,stable angina","bradycardia,severe liver,AF","bradycardia,visual disturbance","strong CYP3A4 inhibitors","5-7.5mg","twice daily","long-term",True,"Cardiovascular"),
  ("Sacubitril-Valsartan","Sacubitril/Valsartan","ARNi","heart failure with reduced EF","pregnancy,history of angioedema,severe renal","hypotension,renal impairment,hyperkalemia","ACEi,lithium","49/51mg to 97/103mg","twice daily","long-term",True,"Cardiovascular"),
  ("Isosorbide mononitrate","ISMN","Nitrate","angina,heart failure","hypotension,severe anemia,sildenafil use","headache,hypotension,reflex tachycardia","sildenafil,vardenafil,tadalafil","20-60mg","once-twice daily","as needed",True,"Cardiovascular"),
  # RESPIRATORY
  ("Salbutamol","Albuterol","Short-acting Beta-2 Agonist","asthma,bronchospasm,COPD,wheezing","tachycardia,hyperthyroidism","tremor,tachycardia,hypokalemia","beta blockers,MAOIs,diuretics","2 puffs 100mcg","PRN or 4x daily","as needed",False,"Respiratory"),
  ("Salmeterol","Salmeterol xinafoate","Long-acting Beta-2 Agonist","asthma maintenance,COPD","asthma monotherapy without ICS","tachycardia,tremor","beta blockers,strong CYP3A4 inhibitors","50mcg","twice daily inhaled","long-term",False,"Respiratory"),
  ("Tiotropium","Tiotropium bromide","Long-acting Anticholinergic","COPD,chronic bronchitis","bladder neck obstruction,narrow-angle glaucoma","dry mouth,constipation,urinary retention","other anticholinergics","18mcg","once daily inhaled","long-term",False,"Respiratory"),
  ("Budesonide","Budesonide","Inhaled Corticosteroid","asthma,COPD,allergic rhinitis","untreated infection","oral candidiasis,dysphonia","ketoconazole,ritonavir","200-400mcg","twice daily inhaled","long-term",False,"Respiratory"),
  ("Fluticasone","Fluticasone propionate","Inhaled Corticosteroid","asthma,allergic rhinitis,COPD","untreated infection","oral candidiasis,dysphonia","ritonavir,ketoconazole","100-500mcg","twice daily inhaled","long-term",False,"Respiratory"),
  ("Montelukast","Montelukast sodium","Leukotriene Antagonist","asthma,allergic rhinitis,exercise-induced bronchospasm","psychiatric disorders history","neuropsychiatric events,headache","rifampicin,phenobarbital","10mg","once daily at night","long-term",False,"Respiratory"),
  ("Theophylline","Theophylline","Methylxanthine","COPD,asthma (adjunct)","seizure disorder,cardiac arrhythmia","seizures,tachycardia,nausea","many drug interactions","200-400mg","twice daily","long-term",True,"Respiratory"),
  ("Ipratropium","Ipratropium bromide","Short-acting Anticholinergic","COPD,acute asthma","narrow-angle glaucoma,BPH","dry mouth,urinary retention","other anticholinergics","40-80mcg","3-4x daily inhaled","as needed",False,"Respiratory"),
  ("Dextromethorphan","Dextromethorphan HBr","Cough Suppressant","dry cough,non-productive cough","MAOIs use","dizziness,drowsiness,serotonin syndrome with MAOIs","MAOIs,SSRIs","10-20mg","every 4-8h PRN","short-term",False,"Respiratory"),
  ("N-Acetylcysteine","N-Acetylcysteine","Mucolytic","productive cough,COPD,paracetamol overdose","active peptic ulcer","nausea,vomiting,bronchospasm","activated charcoal","600mg","twice-thrice daily","short-term",False,"Respiratory"),
  # GI
  ("Omeprazole","Omeprazole","Proton Pump Inhibitor","GERD,peptic ulcer,H pylori,Zollinger-Ellison","liver disease","hypomagnesemia,C. difficile,B12 deficiency","clopidogrel,methotrexate,warfarin","20-40mg","once daily before meal","4-8 weeks",False,"GI"),
  ("Pantoprazole","Pantoprazole sodium","Proton Pump Inhibitor","GERD,peptic ulcer,stress ulcer prophylaxis","liver disease","hypomagnesemia,C. difficile","methotrexate,warfarin","40mg","once-twice daily","4-8 weeks",False,"GI"),
  ("Ranitidine","Ranitidine HCl","H2 Blocker","GERD,peptic ulcer,Zollinger-Ellison","renal (dose adjust)","headache,dizziness,rare hepatotoxicity","warfarin,ketoconazole","150mg","twice daily","4-8 weeks",False,"GI"),
  ("Domperidone","Domperidone","Prokinetic","nausea,vomiting,gastroparesis,GERD","cardiac,liver disease,prolactinoma","QT prolongation,galactorrhea","ketoconazole,erythromycin","10mg","3x daily before meals","1-2 weeks",False,"GI"),
  ("Metoclopramide","Metoclopramide HCl","Prokinetic/Antiemetic","nausea,vomiting,gastroparesis,GERD","Parkinson's,GI obstruction","tardive dyskinesia,extrapyramidal,drowsiness","antipsychotics,opioids","10mg","3x daily before meals","short-term",False,"GI"),
  ("Ondansetron","Ondansetron HCl","5HT3 Antagonist","nausea,vomiting,chemotherapy-induced nausea","congenital QT prolongation","headache,constipation,QT prolongation","serotonergic drugs,apomorphine","4-8mg","every 8-12h PRN","short-term",False,"GI"),
  ("Loperamide","Loperamide HCl","Antidiarrheal","acute diarrhea,IBS diarrhea","bloody diarrhea,pseudomembranous colitis","constipation,abdominal cramps,bloating","ritonavir,P-gp inhibitors","2-4mg","after each loose stool","short-term",False,"GI"),
  ("Lactulose","Lactulose","Laxative/Osmotic","constipation,hepatic encephalopathy","galactosemia,GI obstruction","bloating,flatulence,nausea","mesalamine","15-45ml","once-twice daily","as needed",False,"GI"),
  ("Sulfasalazine","Sulfasalazine","Aminosalicylate","IBD,ulcerative colitis,Crohn's,rheumatoid arthritis","sulfa allergy,porphyria,renal","nausea,headache,male infertility","methotrexate,digoxin","500-1000mg","2-4x daily with food","long-term",True,"GI"),
  ("Mesalazine","Mesalazine","Aminosalicylate","IBD,ulcerative colitis,Crohn's","renal,salicylate allergy","nephrotoxicity,nausea,headache","warfarin,methotrexate","800mg","3x daily","long-term",True,"GI"),
  # PSYCHIATRIC
  ("Sertraline","Sertraline HCl","SSRI","depression,anxiety,OCD,PTSD,panic disorder","MAOIs,pimozide","nausea,sexual dysfunction,insomnia","MAOIs,tramadol,warfarin,triptans","50-100mg","once daily","minimum 6 months",True,"Psychiatric"),
  ("Escitalopram","Escitalopram oxalate","SSRI","depression,generalized anxiety,social anxiety","MAOIs,QT prolongation","nausea,insomnia,sexual dysfunction","MAOIs,triptans,tramadol","10-20mg","once daily","minimum 6 months",True,"Psychiatric"),
  ("Fluoxetine","Fluoxetine HCl","SSRI","depression,OCD,bulimia,panic disorder","MAOIs","nausea,insomnia,agitation,sexual dysfunction","MAOIs,tramadol,pimozide","20-40mg","once daily morning","minimum 6 months",True,"Psychiatric"),
  ("Venlafaxine","Venlafaxine HCl","SNRI","depression,anxiety,neuropathic pain,fibromyalgia","MAOIs,uncontrolled hypertension","hypertension,nausea,sexual dysfunction,discontinuation syndrome","MAOIs,triptans,tramadol","75-225mg","once daily XR","minimum 6 months",True,"Psychiatric"),
  ("Duloxetine","Duloxetine HCl","SNRI","depression,anxiety,neuropathic pain,fibromyalgia","MAOIs,liver,glaucoma","nausea,sweating,hepatotoxicity,hypertension","MAOIs,triptans,NSAIDs,alcohol","30-60mg","once daily","minimum 6 months",True,"Psychiatric"),
  ("Mirtazapine","Mirtazapine","NaSSA","depression,anxiety,insomnia,anorexia","MAOIs","sedation,weight gain,increased appetite","MAOIs,alcohol,benzodiazepines","15-45mg","once daily at night","minimum 6 months",True,"Psychiatric"),
  ("Quetiapine","Quetiapine fumarate","Atypical Antipsychotic","schizophrenia,bipolar,depression adjunct,insomnia","QT prolongation,dementia with psychosis","sedation,metabolic syndrome,tardive dyskinesia","CNS depressants,antihypertensives,antifungals","25-800mg","once-twice daily","long-term",True,"Psychiatric"),
  ("Olanzapine","Olanzapine","Atypical Antipsychotic","schizophrenia,bipolar disorder","dementia,QT prolongation","metabolic syndrome,weight gain,sedation","CNS depressants,antihypertensives","5-20mg","once daily","long-term",True,"Psychiatric"),
  ("Risperidone","Risperidone","Atypical Antipsychotic","schizophrenia,bipolar,autism-related irritability","QT prolongation,dementia","EPS,hyperprolactinemia,metabolic syndrome","CNS depressants,antihypertensives","2-8mg","once-twice daily","long-term",True,"Psychiatric"),
  ("Lithium","Lithium carbonate","Mood Stabilizer","bipolar disorder,mania prevention","renal,thyroid disease,dehydration","tremor,polyuria,hypothyroidism,toxicity","NSAIDs,ACEi,diuretics,many","300-900mg","twice-thrice daily","long-term",True,"Psychiatric"),
  ("Clonazepam","Clonazepam","Benzodiazepine","epilepsy,panic disorder,anxiety,acute seizure","respiratory depression,liver disease","sedation,dependence,cognitive impairment","CNS depressants,alcohol","0.25-2mg","twice-thrice daily","short-term",True,"Psychiatric"),
  ("Alprazolam","Alprazolam","Benzodiazepine","anxiety,panic disorder","respiratory depression,liver,substance abuse","dependence,sedation,memory impairment","CNS depressants,alcohol,antifungals","0.25-1mg","3x daily PRN","short-term",True,"Psychiatric"),
  ("Zolpidem","Zolpidem tartrate","Non-benzo Hypnotic","insomnia","liver,respiratory depression,substance abuse","sleepwalking,dependence,amnesia","CNS depressants,alcohol","5-10mg","at bedtime","short-term",True,"Psychiatric"),
  ("Melatonin","Melatonin","Chronobiotic","insomnia,jet lag,sleep disorder","autoimmune disease","drowsiness,headache","anticoagulants,immunosuppressants","3-10mg","30 min before bedtime","short-term",False,"Psychiatric"),
  # NEUROLOGICAL
  ("Levodopa-Carbidopa","Levodopa/Carbidopa","Dopaminergic","Parkinson's disease","narrow-angle glaucoma,MAOIs","dyskinesia,nausea,postural hypotension,hallucinations","MAOIs,antipsychotics,iron","25/100mg to 50/200mg","3x daily","long-term",True,"Neurology"),
  ("Donepezil","Donepezil HCl","AChE Inhibitor","Alzheimer's dementia,vascular dementia","cardiac conduction disorders","nausea,diarrhea,insomnia,bradycardia","anticholinergics,NSAIDs","5-10mg","once daily at night","long-term",False,"Neurology"),
  ("Memantine","Memantine HCl","NMDA Antagonist","moderate-severe Alzheimer's","severe renal","dizziness,headache,constipation","amantadine,ketamine,dextromethorphan","5-20mg","twice daily","long-term",False,"Neurology"),
  ("Phenytoin","Phenytoin sodium","Anticonvulsant","epilepsy,seizure prophylaxis,trigeminal neuralgia","porphyria,sinus bradycardia","gingival hyperplasia,rash,ataxia,teratogenic","many interactions","100mg","3x daily","long-term",True,"Neurology"),
  ("Carbamazepine","Carbamazepine","Anticonvulsant","epilepsy,trigeminal neuralgia,bipolar","aplastic anemia,porphyria","aplastic anemia,hyponatremia,rash,SJS","many interactions,warfarin,oral contraceptives","200-400mg","twice-thrice daily","long-term",True,"Neurology"),
  ("Valproate","Sodium valproate","Anticonvulsant/Mood Stabilizer","epilepsy,migraine prevention,bipolar","pregnancy,liver disease","hepatotoxicity,teratogenicity,weight gain,hair loss","lamotrigine,warfarin,aspirin","500-1000mg","twice daily","long-term",True,"Neurology"),
  ("Lamotrigine","Lamotrigine","Anticonvulsant","epilepsy,bipolar disorder","SJS history","SJS/TEN,dizziness,headache,diplopia","valproate,carbamazepine,oral contraceptives","25-200mg","twice daily","long-term",True,"Neurology"),
  ("Levetiracetam","Levetiracetam","Anticonvulsant","epilepsy,focal seizures","renal (dose adjust)","somnolence,behavioral changes,dizziness","none known","250-1500mg","twice daily","long-term",True,"Neurology"),
  ("Sumatriptan","Sumatriptan succinate","Triptan","acute migraine,cluster headache","cardiovascular disease,uncontrolled hypertension","chest tightness,flushing,tingling","MAOIs,ergotamines,SSRIs","50-100mg","once per attack","PRN",False,"Neurology"),
  ("Propranolol","Propranolol HCl","Beta Blocker","migraine prevention,hypertension,tremor,anxiety","asthma,bradycardia,heart block","fatigue,bradycardia,bronchospasm","verapamil,clonidine,insulin","40-80mg","twice-thrice daily","long-term",True,"Neurology"),
  ("Baclofen","Baclofen","Muscle Relaxant","spasticity,muscle spasm,multiple sclerosis","seizure disorder,abrupt withdrawal risk","sedation,muscle weakness,confusion,withdrawal","CNS depressants,antihypertensives","5-20mg","3x daily","long-term",True,"Neurology"),
  # ENDOCRINE
  ("Levothyroxine","Levothyroxine sodium","Thyroid Hormone","hypothyroidism,goiter,thyroid cancer","hyperthyroidism,adrenal insufficiency","palpitations,weight loss,tremor if overdosed","calcium,iron,antacids,warfarin","50-100mcg","once daily fasting","long-term",True,"Endocrine"),
  ("Carbimazole","Carbimazole","Antithyroid","hyperthyroidism,Graves disease","pregnancy,agranulocytosis history","agranulocytosis,hepatotoxicity,rash","warfarin","5-20mg","3x daily","until euthyroid",True,"Endocrine"),
  ("Prednisolone","Prednisolone","Corticosteroid","inflammation,autoimmune,asthma,COPD,IBD,allergy","systemic infection,live vaccines","osteoporosis,hyperglycemia,Cushing's,adrenal suppression","NSAIDs,antidiabetics,vaccines","5-60mg","once daily morning","short to long term",True,"Endocrine"),
  ("Dexamethasone","Dexamethasone","Corticosteroid","cerebral edema,COVID-19 severe,anti-inflammatory","systemic fungal infection,live vaccines","hyperglycemia,osteoporosis,immunosuppression","NSAIDs,antidiabetics,vaccines","0.5-10mg","once-twice daily","short-term",True,"Endocrine"),
  ("Testosterone","Testosterone undecanoate","Androgen","hypogonadism,testosterone deficiency","prostate cancer,breast cancer","polycythemia,acne,sleep apnea,cardiovascular","anticoagulants,insulin,corticosteroids","40mg","3x daily with meals","long-term",True,"Endocrine"),
  ("Folic Acid","Folic acid","Vitamin/Supplement","folate deficiency,pregnancy,megaloblastic anemia","pernicious anemia alone","none at usual doses","methotrexate,sulfasalazine","400-5000mcg","once daily","long-term",False,"Supplement"),
  ("Vitamin D3","Cholecalciferol","Supplement","vitamin D deficiency,osteoporosis,bone health","hypercalcemia,sarcoidosis","hypercalcemia,renal stones","thiazides,digoxin","1000-2000 IU","once daily","long-term",False,"Supplement"),
  ("Calcium Carbonate","Calcium carbonate","Supplement/Antacid","osteoporosis,hypocalcemia,heartburn","hypercalcemia,renal stones","constipation,hypercalcemia","iron,tetracyclines,levothyroxine","500-1000mg","twice daily with meals","long-term",False,"Supplement"),
  ("Ferrous Sulfate","Ferrous sulfate","Iron Supplement","iron deficiency anemia","hemochromatosis,hemolytic anemia","constipation,GI upset,dark stools","antacids,tetracyclines,levothyroxine","200mg","once-twice daily fasting","3-6 months",False,"Supplement"),
  # ANTIMICROBIALS
  ("Fluconazole","Fluconazole","Triazole Antifungal","candidiasis,fungal infection,thrush,cryptococcal meningitis","liver disease,pregnancy,cardiac","hepatotoxicity,QT prolongation,rash","warfarin,statins,rifampin,cyclosporine","150-400mg","once daily or single dose","1-14 days",False,"Antifungal"),
  ("Itraconazole","Itraconazole","Triazole Antifungal","aspergillosis,onychomycosis,histoplasmosis","liver disease,heart failure","hepatotoxicity,heart failure,hypokalemia","statins,warfarin,many CYP3A4","100-200mg","once-twice daily with food","4-12 weeks",True,"Antifungal"),
  ("Acyclovir","Acyclovir","Antiviral","herpes simplex,herpes zoster,VZV","renal","nausea,headache,renal toxicity IV","probenecid,nephrotoxics","200-800mg","3-5x daily","5-10 days",False,"Antiviral"),
  ("Oseltamivir","Oseltamivir phosphate","Neuraminidase Inhibitor","influenza treatment and prevention","severe renal","nausea,vomiting,headache","live influenza vaccine","75mg","twice daily","5 days",False,"Antiviral"),
  ("Hydroxychloroquine","Hydroxychloroquine sulfate","Antimalarial/DMARD","malaria,rheumatoid arthritis,lupus,Sjogren's","G6PD deficiency,retinopathy","retinopathy,QT prolongation,cardiomyopathy","digoxin,antidiabetics,QT-prolonging drugs","200-400mg","once-twice daily with food","long-term",True,"Antimalarial"),
  # MUSCULOSKELETAL
  ("Methotrexate","Methotrexate","DMARD/Antimetabolite","rheumatoid arthritis,psoriasis,IBD,cancer","pregnancy,liver disease,renal,immunodeficiency","hepatotoxicity,myelosuppression,mucositis,teratogenic","NSAIDs,folic acid,warfarin,trimethoprim","7.5-25mg SC/oral","once weekly","long-term",True,"Rheumatology"),
  ("Leflunomide","Leflunomide","DMARD","rheumatoid arthritis,psoriatic arthritis","pregnancy,liver disease","hepatotoxicity,hypertension,diarrhea,teratogenic","warfarin,methotrexate","10-20mg","once daily","long-term",True,"Rheumatology"),
  ("Allopurinol","Allopurinol","Xanthine Oxidase Inhibitor","gout,hyperuricemia,uric acid nephropathy","acute gout attack active","SJS/TEN,rash,hepatotoxicity,gout flare initially","warfarin,mercaptopurine,azathioprine","100-300mg","once daily with meals","long-term",False,"Rheumatology"),
  ("Colchicine","Colchicine","Antigout","acute gout,gout prevention,FMF,pericarditis","severe renal,liver disease","nausea,diarrhea,myopathy,myelosuppression","statins,macrolides,antifungals","0.5-1mg","once-twice daily","short to long term",False,"Rheumatology"),
  # DERMATOLOGY / ALLERGY
  ("Cetirizine","Cetirizine HCl","2nd Gen Antihistamine","allergy,allergic rhinitis,urticaria,eczema,hay fever","renal (dose adjust)","drowsiness,dry mouth,headache","alcohol,CNS depressants","10mg","once daily","as needed",False,"Antihistamine"),
  ("Loratadine","Loratadine","2nd Gen Antihistamine","allergic rhinitis,urticaria,hay fever","liver disease","headache,somnolence (rare)","cimetidine,ketoconazole","10mg","once daily","as needed",False,"Antihistamine"),
  ("Fexofenadine","Fexofenadine HCl","2nd Gen Antihistamine","allergic rhinitis,urticaria","renal (dose adjust)","headache,dizziness,nausea","antacids,grapefruit juice","120-180mg","once daily","as needed",False,"Antihistamine"),
  ("Hydrocortisone","Hydrocortisone","Topical Corticosteroid","eczema,dermatitis,psoriasis,allergic reaction","viral skin infection,rosacea","skin atrophy,telangiectasia,striae","other topical steroids","0.5-1% cream","2-3x daily topical","short-term",False,"Dermatology"),
  # OPHTHALMOLOGY
  ("Timolol","Timolol maleate","Beta Blocker Eye Drop","glaucoma,ocular hypertension","asthma,bradycardia,heart block","systemic beta blockade,bradycardia,bronchospasm","systemic beta blockers","0.25-0.5% eye drop","twice daily","long-term",True,"Ophthalmology"),
  ("Latanoprost","Latanoprost","Prostaglandin Analogue","glaucoma,ocular hypertension","uveitis,ocular infection","iris pigmentation,eye redness,lash growth","bimatoprost","0.005% eye drop","once daily at night","long-term",False,"Ophthalmology"),
  # UROLOGY
  ("Tamsulosin","Tamsulosin HCl","Alpha-1 Blocker","BPH,urinary retention,ureteral stones","postural hypotension,cataract surgery","postural hypotension,retrograde ejaculation","PDE5 inhibitors,antihypertensives","0.4mg","once daily after meal","long-term",False,"Urology"),
  ("Finasteride","Finasteride","5-Alpha Reductase Inhibitor","BPH,male pattern baldness","pregnancy exposure","sexual dysfunction,gynecomastia,decreased libido","none significant","1-5mg","once daily","long-term",True,"Urology"),
  ("Oxybutynin","Oxybutynin chloride","Anticholinergic","overactive bladder,urinary incontinence","urinary retention,glaucoma,GI obstruction","dry mouth,constipation,cognitive impairment","other anticholinergics","5mg","2-3x daily","long-term",False,"Urology"),
  # ONCOLOGY SUPPORTIVE
  ("Zoledronic acid","Zoledronic acid","Bisphosphonate","osteoporosis,bone metastasis,hypercalcemia of malignancy","severe renal,pregnancy","osteonecrosis of jaw,renal toxicity,flu-like","nephrotoxics","4-5mg IV","once yearly or per protocol","long-term",True,"Oncology Supportive"),
]

print(f"Seeding {len(medicines)} medicines...")
for m in medicines:
  med = models.MedicineDB(
    name=m[0], generic_name=m[1], drug_class=m[2], indications=m[3],
    contraindications=m[4], side_effects=m[5], interactions=m[6],
    standard_dosage=m[7], standard_frequency=m[8], standard_duration=m[9],
    requires_monitoring=m[10], category=m[11]
  )
  db.add(med)
db.commit()
print(f"✓ {len(medicines)} medicines seeded")

# ═══════════════════════════════════════════════════════════════════════
# 2. PATIENTS — 100 realistic patients
# ═══════════════════════════════════════════════════════════════════════
NAMES_M = ["Rajesh Kumar","Amit Sharma","Vikram Nair","Mohammed Al-Hassan","Suresh Patel",
  "Arun Singh","Deepak Joshi","Rahul Gupta","Sanjay Mehta","Anand Reddy","Manoj Tiwari",
  "Pradeep Rao","Ravi Shankar","Krishnan Iyer","Ajay Verma","Hari Prasad","Dinesh Shah",
  "Ramesh Pandey","Gopal Mukherjee","Nitin Saxena","Arjun Bose","Sunil Choudhary",
  "Vinod Mishra","Rohit Agarwal","Kapil Dev","Narendra Sinha","Ashok Yadav",
  "Mahesh Tripathi","Saurabh Srivastava","Pankaj Dubey","Kiran Rao","Balu Nair",
  "Yogesh Kulkarni","Santosh Patil","Ganesh Bhatt","Tarun Bajaj","Dev Anand","Raj Malhotra",
  "Vikas Chopra","Harish Batra","Shiv Kumar","Paresh Rawal","Aakash Mehta","Dhruv Patel",
  "Rohan Dixit","Siddharth Jain","Aman Khanna","Nikhil Pandey","Varun Kapoor","Kunal Shah"]

NAMES_F = ["Priya Sharma","Anita Patel","Sunita Devi","Lakshmi Nair","Kavita Singh",
  "Meera Gupta","Rekha Mehta","Poonam Rao","Geeta Reddy","Nisha Tiwari","Sonia Gandhi",
  "Usha Verma","Radha Krishnan","Savita Joshi","Asha Bhatt","Beena Shah","Lata Mangeshkar",
  "Mala Sinha","Sneha Patil","Divya Mishra","Ritu Agarwal","Pooja Saxena","Shruti Bose",
  "Neha Choudhary","Swati Verma","Madhuri Dixit","Rani Mukherjee","Vidya Balan",
  "Deepika Padukone","Shilpa Shetty","Ankita Lokhande","Nandita Das","Shabana Azmi",
  "Hema Malini","Jaya Bachchan","Revathi Pillai","Padmini Kolhapure","Sharmila Tagore",
  "Sridevi Kapoor","Smita Patil","Rohini Hattangadi","Seema Biswas","Tabu Hashmi",
  "Kajol Devgn","Rani Kapoor","Sunidhi Chauhan","Alka Yagnik","Shreya Ghoshal","Usha Uthup","Kavitha Krishnamurthy"]

BLOOD_GROUPS = ["A+","A-","B+","B-","O+","O-","AB+","AB-"]
DEPARTMENTS = ["General Medicine","Cardiology","Endocrinology","Nephrology","Pulmonology",
  "Neurology","Gastroenterology","Psychiatry","Rheumatology","Oncology","Orthopedics","Dermatology"]
DOCTORS = ["Dr. Vikram Nair","Dr. Anjali Mehta","Dr. Suresh Patel","Dr. Priya Ramesh",
  "Dr. Mohammed Farooq","Dr. Lakshmi Iyer","Dr. Arun Kumar","Dr. Neha Sharma",
  "Dr. Rajesh Gupta","Dr. Sunita Rao","Dr. Deepak Malhotra","Dr. Kavita Singh"]

CONDITIONS_POOL = [
  ("Hypertension", {"hypertension":True}),
  ("Type 2 Diabetes", {"diabetes":True}),
  ("Asthma", {}),
  ("Chronic Kidney Disease", {"kidney_disease":True}),
  ("Coronary Artery Disease", {"heart_disease":True}),
  ("Heart Failure", {"heart_disease":True}),
  ("COPD", {}),
  ("Hypothyroidism", {}),
  ("Hyperlipidemia", {}),
  ("Depression", {}),
  ("Anxiety Disorder", {}),
  ("Epilepsy", {}),
  ("Rheumatoid Arthritis", {}),
  ("Osteoarthritis", {}),
  ("Gout", {}),
  ("GERD", {}),
  ("Irritable Bowel Syndrome", {}),
  ("Liver Cirrhosis", {"liver_disease":True}),
  ("Atrial Fibrillation", {"heart_disease":True}),
  ("Parkinson's Disease", {}),
  ("Alzheimer's Disease", {}),
  ("Migraine", {}),
  ("Ulcerative Colitis", {}),
  ("Psoriasis", {}),
  ("Bipolar Disorder", {}),
  ("Schizophrenia", {}),
  ("Multiple Sclerosis", {}),
  ("Lupus", {}),
  ("Anemia", {}),
  ("Hyperthyroidism", {}),
]

ALLERGY_POOL = ["","","","","Penicillin","Sulfa drugs","NSAIDs","Aspirin","Codeine",
  "Amoxicillin","Contrast dye","Latex","Peanuts","Iodine","Tramadol","Tetracycline",""]

SYMPTOMS_BY_CONDITION = {
  "Hypertension": ["headache,dizziness,blurred vision", "chest pain,headache", "nausea,dizziness"],
  "Type 2 Diabetes": ["polyuria,polydipsia,fatigue", "blurred vision,fatigue,frequent urination", "weight loss,polyuria"],
  "Asthma": ["wheezing,shortness of breath,chest tightness", "dyspnea,cough,wheezing", "breathlessness,wheezing"],
  "Chronic Kidney Disease": ["fatigue,swelling,decreased urine output", "nausea,edema,fatigue", "oliguria,swelling,hypertension"],
  "Heart Failure": ["dyspnea,orthopnea,edema", "breathlessness,swelling,fatigue", "PND,edema,dyspnea on exertion"],
  "COPD": ["chronic cough,sputum,dyspnea", "breathlessness,wheezing,chronic productive cough"],
  "Depression": ["persistent sadness,anhedonia,fatigue", "low mood,insomnia,loss of interest", "hopelessness,fatigue,sleep disturbance"],
  "Anxiety Disorder": ["restlessness,palpitations,worry", "excessive anxiety,insomnia,tremor"],
  "Migraine": ["severe headache,nausea,photophobia", "pulsating headache,vomiting,sensitivity to light"],
  "GERD": ["heartburn,regurgitation,dysphagia", "acid reflux,chest discomfort,sour taste"],
  "Epilepsy": ["seizures,loss of consciousness", "convulsions,postictal confusion"],
  "Gout": ["acute joint pain,swelling,redness of great toe", "podagra,joint inflammation,hyperuricemia"],
  "Rheumatoid Arthritis": ["joint pain,stiffness,swelling", "morning stiffness,symmetric joint swelling,fatigue"],
  "Osteoarthritis": ["knee pain,stiffness,crepitus", "hip pain,joint stiffness,limited range of motion"],
}

def random_symptoms(conditions):
  for cond in conditions:
    cname = cond[0]
    if cname in SYMPTOMS_BY_CONDITION:
      return random.choice(SYMPTOMS_BY_CONDITION[cname])
  return "fatigue,pain,discomfort"

print("Seeding 100 patients...")
all_names = [(n, "male") for n in NAMES_M] + [(n, "female") for n in NAMES_F]
random.shuffle(all_names)
all_names = all_names[:100]

patients_created = []
for i, (name, gender) in enumerate(all_names):
  age = random.randint(18, 88)
  dob_year = 2026 - age
  dob = f"{dob_year}-{random.randint(1,12):02d}-{random.randint(1,28):02d}"

  # Pick 1-4 conditions based on age
  max_conditions = 1 if age < 35 else (2 if age < 50 else (3 if age < 65 else 4))
  n_conditions = random.randint(1, max_conditions)
  chosen_conditions = random.sample(CONDITIONS_POOL, n_conditions)
  condition_names = [c[0] for c in chosen_conditions]
  condition_str = ", ".join(condition_names)

  # Aggregate boolean flags
  flags = {"diabetes": False, "hypertension": False, "heart_disease": False,
           "kidney_disease": False, "liver_disease": False}
  for _, flag_dict in chosen_conditions:
    for k, v in flag_dict.items():
      if v: flags[k] = True

  allergy = random.choice(ALLERGY_POOL)
  smoking = random.random() < (0.25 if age > 40 else 0.1)
  alcohol = random.random() < 0.2

  # Current medications based on conditions
  med_map = {
    "Hypertension": random.choice(["Amlodipine 5mg","Losartan 50mg","Enalapril 5mg","Metoprolol 25mg"]),
    "Type 2 Diabetes": random.choice(["Metformin 500mg","Glimepiride 2mg","Metformin 1000mg"]),
    "Asthma": "Salbutamol inhaler, Budesonide inhaler",
    "COPD": "Tiotropium inhaler, Salbutamol inhaler",
    "Hypothyroidism": "Levothyroxine 50mcg",
    "Hyperlipidemia": random.choice(["Atorvastatin 10mg","Rosuvastatin 10mg"]),
    "GERD": "Omeprazole 20mg",
    "Depression": "Sertraline 50mg",
    "Anxiety Disorder": "Escitalopram 10mg",
    "Migraine": "Propranolol 40mg",
    "Epilepsy": "Levetiracetam 500mg",
    "Gout": "Allopurinol 100mg",
  }
  current_meds_list = [med_map[c] for c in condition_names if c in med_map]
  current_meds = ", ".join(current_meds_list) if current_meds_list else ""

  p = models.Patient(
    full_name=name, date_of_birth=dob, age=age, gender=gender,
    blood_group=random.choice(BLOOD_GROUPS),
    contact_phone=f"+91-{random.randint(7000000000,9999999999)}",
    contact_email=f"{name.lower().replace(' ','.')}{random.randint(10,99)}@email.com",
    address=f"House {random.randint(1,500)}, Sector {random.randint(1,50)}, {random.choice(['Delhi','Mumbai','Bangalore','Chennai','Hyderabad','Pune','Kolkata','Ahmedabad'])}",
    emergency_contact=f"Family Member: +91-{random.randint(7000000000,9999999999)}",
    allergies=allergy,
    chronic_conditions=condition_str,
    current_medications=current_meds,
    smoking=smoking, alcohol=alcohol,
    **flags,
  )
  db.add(p)
  patients_created.append((p, chosen_conditions))

db.flush()
print(f"✓ 100 patients created")

# ═══════════════════════════════════════════════════════════════════════
# 3. MEDICAL HISTORY — 2-5 visits per patient
# ═══════════════════════════════════════════════════════════════════════
print("Seeding medical history records...")
history_count = 0
all_histories = []

for p, conditions in patients_created:
  n_visits = random.randint(2, 5)
  for v in range(n_visits):
    days_ago = random.randint(v * 30, v * 90 + 180)
    visit_date = datetime.utcnow() - timedelta(days=days_ago)

    symptoms = random_symptoms(conditions)
    cond_name = random.choice(conditions)[0]
    bp_s = random.randint(100, 180) if p.hypertension else random.randint(100, 130)
    bp_d = random.randint(60, 110) if p.hypertension else random.randint(60, 85)
    hr = random.randint(55, 110)
    temp = round(random.uniform(36.2, 39.5), 1)
    weight = round(random.uniform(45, 110), 1)
    spo2 = round(random.uniform(92, 99), 1) if p.kidney_disease or p.heart_disease else round(random.uniform(96, 99), 1)

    lab = ""
    if p.diabetes:
      hba1c = round(random.uniform(6.5, 11.0), 1)
      glucose = random.randint(120, 320)
      lab += f"HbA1c: {hba1c}%, FBS: {glucose}mg/dL. "
    if p.kidney_disease:
      creat = round(random.uniform(1.5, 6.0), 1)
      egfr = random.randint(12, 55)
      lab += f"Creatinine: {creat}mg/dL, eGFR: {egfr}. "
    if p.heart_disease:
      lab += f"Troponin: {'Positive' if random.random()<0.2 else 'Negative'}. BNP: {random.randint(100,800)}pg/mL. "
    if p.liver_disease:
      alt = random.randint(45, 400)
      lab += f"ALT: {alt}U/L, AST: {random.randint(40,300)}U/L. "

    diag_map = {
      "Hypertension": random.choice(["Uncontrolled hypertension","Hypertensive urgency","Essential hypertension - stable"]),
      "Type 2 Diabetes": random.choice(["Uncontrolled T2DM","T2DM with good glycemic control","T2DM - medication review"]),
      "Asthma": random.choice(["Acute asthma exacerbation","Asthma - stable","Asthma poorly controlled"]),
      "Chronic Kidney Disease": random.choice(["CKD Stage 3","CKD Stage 4","CKD progression"]),
      "Heart Failure": random.choice(["Decompensated heart failure","HFrEF - stable","Acute HF exacerbation"]),
      "COPD": random.choice(["Acute COPD exacerbation","COPD - stable","COPD with infection"]),
      "Depression": random.choice(["Major depressive episode","Depression - partial response","Depression in remission"]),
      "Migraine": random.choice(["Acute migraine attack","Chronic migraine","Migraine with aura"]),
    }
    diagnosis = diag_map.get(cond_name, f"{cond_name} - follow up")

    follow_up_days = random.randint(14, 90)
    follow_up = (visit_date + timedelta(days=follow_up_days)).strftime("%Y-%m-%d")

    h = models.MedicalHistory(
      patient_id=p.id, visit_date=visit_date,
      chief_complaint=f"Follow-up for {cond_name}" if v > 0 else f"Initial consultation for {cond_name}",
      symptoms=symptoms, diagnosis=diagnosis,
      doctor_name=random.choice(DOCTORS), department=random.choice(DEPARTMENTS),
      vital_bp_systolic=bp_s, vital_bp_diastolic=bp_d,
      vital_heart_rate=hr, vital_temperature=temp,
      vital_weight=weight, vital_spo2=spo2,
      lab_notes=lab if lab else None,
      notes=f"Patient reviewed. {diagnosis}. Medication adjusted as needed. Follow-up in {follow_up_days} days.",
      follow_up_date=follow_up,
    )
    db.add(h)
    all_histories.append((p, h))
    history_count += 1

db.flush()
print(f"✓ {history_count} history records created")

# ═══════════════════════════════════════════════════════════════════════
# 4. PRESCRIPTIONS — 1-3 per patient
# ═══════════════════════════════════════════════════════════════════════
print("Seeding prescriptions...")
rx_count = 0

CONDITION_RX = {
  "Hypertension": [
    [("Amlodipine","Amlodipine besylate","5mg","Once daily","Long-term","Take in morning"),
     ("Enalapril","Enalapril maleate","5mg","Once daily","Long-term","Monitor renal function")],
    [("Losartan","Losartan potassium","50mg","Once daily","Long-term","Monitor potassium"),
     ("Hydrochlorothiazide","HCTZ","12.5mg","Once daily","Long-term","Take in morning")],
    [("Telmisartan","Telmisartan","40mg","Once daily","Long-term",""),
     ("Amlodipine","Amlodipine besylate","5mg","Once daily","Long-term","")],
  ],
  "Type 2 Diabetes": [
    [("Metformin","Metformin HCl","500mg","Twice daily with meals","Long-term","Take with food"),
     ("Glimepiride","Glimepiride","2mg","Once at breakfast","Long-term","Monitor glucose")],
    [("Metformin","Metformin HCl","1000mg","Twice daily","Long-term",""),
     ("Sitagliptin","Sitagliptin","100mg","Once daily","Long-term","")],
    [("Empagliflozin","Empagliflozin","10mg","Once daily","Long-term",""),
     ("Metformin","Metformin HCl","500mg","Twice daily","Long-term","")],
  ],
  "Asthma": [
    [("Salbutamol","Albuterol","2 puffs 100mcg","PRN","As needed","Use for relief"),
     ("Budesonide","Budesonide","200mcg","Twice daily inhaled","Long-term","Rinse mouth after")],
    [("Salbutamol","Albuterol","2 puffs","PRN","As needed",""),
     ("Montelukast","Montelukast sodium","10mg","Once daily at night","Long-term","")],
  ],
  "COPD": [
    [("Tiotropium","Tiotropium bromide","18mcg","Once daily inhaled","Long-term",""),
     ("Salbutamol","Albuterol","2 puffs","PRN","As needed",""),
     ("Fluticasone","Fluticasone propionate","250mcg","Twice daily","Long-term","")],
  ],
  "Heart Failure": [
    [("Furosemide","Furosemide","40mg","Once daily","Long-term","Monitor electrolytes"),
     ("Carvedilol","Carvedilol","6.25mg","Twice daily","Long-term","With food"),
     ("Enalapril","Enalapril maleate","5mg","Twice daily","Long-term","Monitor renal"),
     ("Spironolactone","Spironolactone","25mg","Once daily","Long-term","Monitor potassium")],
  ],
  "Depression": [
    [("Sertraline","Sertraline HCl","50mg","Once daily morning","6 months","Take regularly")],
    [("Escitalopram","Escitalopram oxalate","10mg","Once daily","6 months","")],
    [("Fluoxetine","Fluoxetine HCl","20mg","Once daily morning","6 months","")],
  ],
  "Anxiety Disorder": [
    [("Escitalopram","Escitalopram oxalate","10mg","Once daily","6 months",""),
     ("Clonazepam","Clonazepam","0.5mg","Twice daily PRN","Short-term","Avoid alcohol")],
  ],
  "GERD": [
    [("Omeprazole","Omeprazole","20mg","Once daily before breakfast","8 weeks","")],
    [("Pantoprazole","Pantoprazole sodium","40mg","Once daily","8 weeks",""),
     ("Domperidone","Domperidone","10mg","3x daily before meals","4 weeks","")],
  ],
  "Hypothyroidism": [
    [("Levothyroxine","Levothyroxine sodium","50mcg","Once daily fasting","Long-term","Take 30min before breakfast")],
  ],
  "Hyperlipidemia": [
    [("Atorvastatin","Atorvastatin calcium","10mg","Once daily at night","Long-term","")],
    [("Rosuvastatin","Rosuvastatin calcium","10mg","Once daily","Long-term","")],
  ],
  "Gout": [
    [("Allopurinol","Allopurinol","100mg","Once daily with meals","Long-term","Increase fluids"),
     ("Colchicine","Colchicine","0.5mg","Twice daily","Short-term",""),
     ("Ibuprofen","Ibuprofen","400mg","3x daily with food","10 days","")],
  ],
  "Migraine": [
    [("Sumatriptan","Sumatriptan succinate","50mg","At onset of migraine","PRN",""),
     ("Propranolol","Propranolol HCl","40mg","Twice daily","Long-term","Preventive")],
  ],
  "Epilepsy": [
    [("Levetiracetam","Levetiracetam","500mg","Twice daily","Long-term","")],
    [("Carbamazepine","Carbamazepine","200mg","Twice daily","Long-term","Monitor LFTs")],
  ],
  "Rheumatoid Arthritis": [
    [("Methotrexate","Methotrexate","10mg","Once weekly","Long-term","With folic acid"),
     ("Folic Acid","Folic acid","5mg","6 days/week","Long-term","Avoid on MTX day"),
     ("Ibuprofen","Ibuprofen","400mg","Twice daily with food","As needed","")],
  ],
  "Chronic Kidney Disease": [
    [("Losartan","Losartan potassium","25mg","Once daily","Long-term","Monitor renal function"),
     ("Furosemide","Furosemide","40mg","Once daily","Long-term","Monitor electrolytes"),
     ("Calcium Carbonate","Calcium carbonate","500mg","Twice daily with meals","Long-term","Phosphate binder")],
  ],
  "Parkinson's Disease": [
    [("Levodopa-Carbidopa","Levodopa/Carbidopa","25/100mg","3x daily","Long-term","Avoid protein-rich food")],
  ],
}

for p, conditions in patients_created:
  n_rx = random.randint(1, 3)
  patient_histories = [h for (pt, h) in all_histories if pt.id == p.id]

  for rx_num in range(n_rx):
    visit = patient_histories[rx_num] if rx_num < len(patient_histories) else patient_histories[0]
    cond_name = random.choice(conditions)[0]
    rx_template = CONDITION_RX.get(cond_name)
    if not rx_template:
      items_data = [("Paracetamol","Acetaminophen","500mg","3x daily PRN","5 days","After meals")]
    else:
      items_data = random.choice(rx_template)

    rx = models.Prescription(
      patient_id=p.id, visit_id=visit.id,
      doctor_name=visit.doctor_name,
      diagnosis_summary=visit.diagnosis,
      notes="Review in 4 weeks. Monitor as advised.",
      is_active=(rx_num == 0),
      prescribed_date=visit.visit_date + timedelta(hours=random.randint(1, 3)),
    )
    db.add(rx); db.flush()

    for med_name, gen_name, dose, freq, dur, instr in items_data:
      item = models.PrescriptionItem(
        prescription_id=rx.id, medicine_name=med_name, generic_name=gen_name,
        dosage=dose, frequency=freq, duration=dur, instructions=instr, route="oral",
      )
      db.add(item)

    rx_count += 1

db.commit()
print(f"✓ {rx_count} prescriptions created")
print("\n✅ Seed complete! Summary:")
print(f"   💊 {len(medicines)} medicines")
print(f"   👥 100 patients")
print(f"   🏥 {history_count} medical history records")
print(f"   📋 {rx_count} prescriptions")
db.close()
