import pandas as pd
import random
from datetime import datetime, timedelta
import names
import os

# -------------------------------
# CONFIGURATION
# -------------------------------
random.seed(42)
OUTPUT_DIR = "."
NUM_ENCOUNTERS = 500
NUM_UNIQUE_PATIENTS = 380  # ~380 unique patients, some with multiple visits

# -------------------------------
# DATA LISTS
# -------------------------------
genders = ['Male', 'Female']
races = ['White', 'Black', 'Hispanic', 'Asian', 'Other']
insurances = ['Blue Cross', 'Aetna', 'UnitedHealth', 'Medicare', 'Medicaid', 'No Insurance']
providers = ['Dr. Patel', 'Dr. Smith', 'Dr. Johnson', 'Dr. Lee', 'NP Lee']
encounter_types = ['Office Visit', 'Follow-up', 'Telehealth', 'Urgent Visit']
chief_complaints = ['Cough', 'Fever', 'Fatigue', 'Pain', 'Routine checkup', 'Injury', 'Follow-up', 'Annual wellness', 'Diabetes check', 'Hypertension']

cpt_codes = [
    ('99214', 'Office Visit - Level 4', 185.00),
    ('99213', 'Office Visit - Level 3', 120.00),
    ('99215', 'Office Visit - Level 5', 220.00),
    ('99203', 'New Patient - Level 3', 170.00),
    ('99396', 'Periodic GYN Exam', 145.00),
    ('83036', 'HbA1c Test', 25.00),
    ('90834', 'Psychotherapy 45 min', 130.00),
    ('94640', 'Nebulizer Treatment', 45.00),
    ('90471', 'Flu Vaccine Admin', 25.00),
    ('81001', 'Urinalysis', 15.00),
    ('84153', 'PSA Screening', 40.00),
    ('84439', 'TSH Test', 30.00),
    ('76819', 'Fetal Biophysical Profile', 180.00),
    ('93000', 'EKG with Interpretation', 75.00),
    ('95810', 'Polysomnography', 1200.00),
    ('77080', 'DEXA Scan', 150.00),
    ('11981', 'Contraceptive Implant Insert', 450.00),
    ('59400', 'OB Global Care', 1200.00),
]

diagnoses = [
    ('Z00.00', 'General exam'),
    ('J02.9', 'Acute pharyngitis'),
    ('R05', 'Cough'),
    ('M79.1', 'Myalgia'),
    ('I10', 'Hypertension'),
    ('E11.9', 'Diabetes'),
    ('F41.1', 'Anxiety'),
    ('G43.909', 'Migraine'),
    ('J44.1', 'COPD exacerbation'),
    ('M54.5', 'Low back pain'),
    ('Z01.419', 'GYN exam'),
    ('S93.401A', 'Ankle sprain'),
    ('Z23', 'Flu vaccine'),
    ('Z34.82', 'Pregnancy 20w'),
    ('Z34.83', 'Pregnancy 32w'),
    ('I50.9', 'Heart failure'),
    ('L70.0', 'Acne'),
    ('R07.9', 'Chest pain'),
    ('F32.9', 'Depression'),
    ('Z12.5', 'Prostate screening'),
    ('E03.9', 'Hypothyroidism'),
    ('H66.90', 'Otitis media'),
    ('N39.0', 'UTI'),
    ('G47.33', 'Sleep apnea'),
    ('M81.0', 'Osteoporosis'),
    ('S63.501A', 'Wrist sprain'),
]

medications = ['Atorvastatin 20mg daily', 'Lisinopril 10mg daily', 'Metformin 500mg BID', 'None', 'Aspirin 81mg daily',
                'Sertraline 50mg daily', 'Sumatriptan 100mg PRN', 'Albuterol inhaler', 'Levothyroxine 88mcg daily', 'OCP (Lo Loestrin)']

allergies = ['None', 'Penicillin', 'Peanuts', 'Latex', 'Sulfa', 'Codeine', 'NSAIDs', 'Shellfish']

denial_reasons = [
    ('CO-16', 'Claim lacks information'),
    ('CO-45', 'Charge exceeds fee schedule'),
    ('CO-97', 'Service included in another'),
    ('PR-96', 'Non-covered service'),
    ('OA-23', 'Preventive not covered'),
    ('CO-97', 'Duplicate service'),
]

# -------------------------------
# GENERATE PATIENTS & ENCOUNTERS
# -------------------------------
patients = []
encounters = []
encounter_id = 1

for pid in range(1, NUM_UNIQUE_PATIENTS + 1):
    dob = datetime(1950 + random.randint(0, 70), random.randint(1, 12), random.randint(1, 28)).strftime('%Y-%m-%d')
    patient = {
        'Patient_ID': pid,
        'Full_Name': names.get_full_name(),
        'DOB': dob,
        'Gender': random.choice(genders),
        'Race_Ethnicity': random.choice(races),
        'Phone': f"555-{random.randint(100,999)}-{random.randint(1000,9999)}",
        'Email': f"patient{pid}@example.com",
        'Address': f"{random.randint(1000,9999)} {random.choice(['Oak', 'Elm', 'Pine', 'Main', 'Cedar', 'Maple'])} St, City{random.randint(1,10)}",
        'Insurance': random.choice(insurances)
    }
    patients.append(patient)

    # 1 to 4 visits per patient
    num_visits = random.choices([1, 2, 3, 4], weights=[0.5, 0.35, 0.1, 0.05])[0]
    base_date = datetime(2025, 1, 1)
    for v in range(num_visits):
        enc_date = base_date + timedelta(days=random.randint(0, 300) + v * random.randint(30, 90))
        cpt, desc, billed = random.choice(cpt_codes)
        diag_code, diag_desc = random.choice(diagnoses)

        encounter = {
            'Patient_ID': pid,
            'Encounter_ID': encounter_id,
            **{k: patient[k] for k in ['Full_Name', 'DOB', 'Gender', 'Race_Ethnicity', 'Phone', 'Email', 'Address', 'Insurance']},
            'Encounter_Date': enc_date.strftime('%Y-%m-%d'),
            'Encounter_Type': random.choice(encounter_types),
            'Chief_Complaint': random.choice(chief_complaints) if v == 0 else 'Follow-up',
            'Provider': random.choice(providers),
            'BP': f"{random.randint(100,150)}/{random.randint(60,95)}",
            'Heart_Rate': random.randint(60, 110),
            'Temperature': round(random.uniform(98.0, 100.8), 1),
            'BMI': round(random.uniform(18.5, 35.0), 1),
            'Diagnosis_Code': diag_code,
            'Diagnosis_Description': diag_desc,
            'CPT_Code': cpt,
            'CPT_Description': desc,
            'Billed_Amount': billed,
            'Medication': random.choice(medications),
            'Allergies': random.choice(allergies)
        }
        encounters.append(encounter)
        encounter_id += 1

# Trim or pad to exactly 500
encounters = encounters[:NUM_ENCOUNTERS]
if len(encounters) < NUM_ENCOUNTERS:
    extra = NUM_ENCOUNTERS - len(encounters)
    for _ in range(extra):
        enc = random.choice(encounters).copy()
        enc['Encounter_ID'] = encounter_id
        enc['Encounter_Date'] = (datetime.strptime(enc['Encounter_Date'], '%Y-%m-%d') + timedelta(days=random.randint(30, 90))).strftime('%Y-%m-%d')
        enc['Chief_Complaint'] = 'Follow-up'
        encounters.append(enc)
        encounter_id += 1

# -------------------------------
# GENERATE CLAIMS (One per Encounter)
# -------------------------------
claims = []
claim_id = 1

for enc in encounters:
    pid = enc['Patient_ID']
    eid = enc['Encounter_ID']
    service_date = enc['Encounter_Date']
    payer = enc['Insurance']
    billed = enc['Billed_Amount']
    allowed = round(billed * random.uniform(0.7, 0.95), 2)
    cpt = enc['CPT_Code']

    # Simulate claim attempts
    attempts = random.choices(
        [1, 2, 3],  # 82% approve 1st, 14% 2nd, 4% 3rd or denied
        weights=[0.82, 0.14, 0.04]
    )[0]

    for attempt in range(1, attempts + 1):
        submitted = datetime.strptime(service_date, '%Y-%m-%d') + timedelta(days=random.randint(1, 3))
        processed = submitted + timedelta(days=random.randint(3, 10))

        status = 'Approved' if attempt == attempts else 'Denied'
        denial_code = random.choice(denial_reasons)[0] if status == 'Denied' else ''
        denial_desc = random.choice(denial_reasons)[1] if status == 'Denied' else ''

        paid = allowed if status == 'Approved' else 0.0

        claim = {
            'Claim_ID': f"CLM{claim_id:06d}",
            'Patient_ID': pid,
            'Encounter_ID': eid,
            'Full_Name': enc['Full_Name'],
            'Encounter_Date': service_date,
            'Service_Date': service_date,
            'CPT_Code': cpt,
            'Description': enc['CPT_Description'],
            'Provider': enc['Provider'],
            'Billed_Amount': billed,
            'Allowed_Amount': allowed,
            'Paid_Amount': paid,
            'Claim_Submitted_Date': submitted.strftime('%Y-%m-%d'),
            'Claim_Processed_Date': processed.strftime('%Y-%m-%d'),
            'Submission_Attempt': attempt,
            'Claim_Status': status,
            'Denial_Reason': f"{denial_code}: {denial_desc}" if denial_code else '',
            'Payer': payer,
            'Resubmission_Date': (processed + timedelta(days=5)).strftime('%Y-%m-%d') if attempt < attempts else '',
            'Final_Resolution_Date': processed.strftime('%Y-%m-%d') if status == 'Approved' else ''
        }
        claims.append(claim)
        claim_id += 1

        if status == 'Approved':
            break  # Only final approval has payment

# -------------------------------
# SAVE TO CSV
# -------------------------------
os.makedirs(OUTPUT_DIR, exist_ok=True)

ehr_df = pd.DataFrame(encounters)
claims_df = pd.DataFrame(claims)

ehr_file = os.path.join(OUTPUT_DIR, "ehr_encounters_500.csv")
claims_file = os.path.join(OUTPUT_DIR, "claims_500_encounters.csv")

ehr_df.to_csv(ehr_file, index=False)
claims_df.to_csv(claims_file, index=False)

print(f"Generated {len(ehr_df)} encounters -> {ehr_file}")
print(f"Generated {len(claims_df)} claim records -> {claims_file}")
print("\nSample Encounter:")
print(ehr_df.head(1).T)
print("\nSample Claim:")
print(claims_df[claims_df['Claim_Status'] == 'Approved'].head(1).T)