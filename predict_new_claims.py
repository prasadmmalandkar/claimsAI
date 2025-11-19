import pandas as pd
import random
from datetime import datetime, timedelta
import os

# -------------------------------------------------
# CONFIG
# -------------------------------------------------
EHR_FILE = "ehr_encounters_500.csv"
CLAIMS_FILE = "claims_500_encounters.csv"
NEW_FULL_FILE = "new_15_encounters_full.csv"      # For upload
PREDICTIONS_FILE = "predicted_claims_15.csv"      # For review

# -------------------------------------------------
# Load Historical Data
# -------------------------------------------------
print("Loading historical data...")
try:
    ehr_df = pd.read_csv(EHR_FILE)
    claims_df = pd.read_csv(CLAIMS_FILE)
except FileNotFoundError as e:
    print(f"Error: {e}")
    exit()

# Final claim status per encounter
final_claims = claims_df[claims_df['Claim_Status'].isin(['Approved', 'Denied'])]
final_claims = final_claims.drop_duplicates(subset=['Encounter_ID'], keep='last')

historical = pd.merge(ehr_df, final_claims[['Encounter_ID', 'Claim_Status', 'Denial_Reason']],
                      on='Encounter_ID', how='left', suffixes=('', '_hist'))
historical['Claim_Status'] = historical['Claim_Status'].fillna('Approved')

# -------------------------------------------------
# Prediction Engine
# -------------------------------------------------
def predict_claim(row):
    payer = row['Insurance']
    cpt = row['CPT_Code']
    diag = row['Diagnosis_Code']
    provider = row['Provider']
    bmi = row['BMI']
    age = row['Age']

    high_risk_cpts = ['99395', '99396', '59400', '95810', '77080']
    if cpt in high_risk_cpts and payer in ['UnitedHealth', 'No Insurance']:
        return 'Denied', 'OA-23: Preventive/high-cost not covered'

    payer_rates = {
        'UnitedHealth': 0.25, 'No Insurance': 0.45, 'Medicaid': 0.20,
        'Medicare': 0.08, 'Blue Cross': 0.12, 'Aetna': 0.15
    }
    if random.random() < payer_rates.get(payer, 0.15):
        return 'Denied', 'PR-96: Non-covered service'

    if diag.startswith('Z') and cpt.startswith('992') and payer in ['UnitedHealth', 'Medicaid']:
        return 'Denied', 'CO-97: Bundled with preventive'

    prov_stats = historical[historical['Provider'] == provider]['Claim_Status'].value_counts(normalize=True)
    if 'Denied' in prov_stats and prov_stats['Denied'] > 0.30:
        return 'Denied', 'CO-16: Provider documentation pattern'

    if bmi > 35 and diag != 'E11.9':
        return 'Denied', 'CO-45: Obesity service not justified'

    if age < 18 and cpt in ['84153', '77080']:
        return 'Denied', 'CO-97: Age-inappropriate'

    return 'Approved', ''

# -------------------------------------------------
# Generate 15 NEW Encounters (with ALL required columns)
# -------------------------------------------------
random.seed(100)
new_encounters = []

first_names = ["Emma", "Liam", "Olivia", "Noah", "Ava", "Isabella", "Sophia", "Jackson", "Lucas", "Mia"]
last_names = ["Rivera", "Chen", "Patel", "Kim", "Nguyen", "Torres", "Ali", "Gomez", "Singh", "Fernandez"]

for i in range(1, 16):
    dob = datetime(1950 + random.randint(0, 75), random.randint(1, 12), random.randint(1, 28))
    age = (datetime(2025, 11, 1) - dob).days // 365
    name = f"{random.choice(first_names)} {random.choice(last_names)}"

    # CPT & Diagnosis
    cpt_options = [
        ('99214', 'Office Visit - Level 4', 185.00),
        ('99213', 'Office Visit - Level 3', 120.00),
        ('99396', 'Periodic GYN Exam', 145.00),
        ('83036', 'HbA1c Test', 25.00),
        ('95810', 'Polysomnography', 1200.00),
        ('77080', 'DEXA Scan', 150.00),
        ('84153', 'PSA Screening', 40.00),
    ]
    cpt, cpt_desc, billed = random.choice(cpt_options)

    diag_options = [
        ('Z00.00', 'General exam'), ('I10', 'Hypertension'), ('E11.9', 'Diabetes'),
        ('M81.0', 'Osteoporosis'), ('Z12.5', 'Prostate screening'), ('G47.33', 'Sleep apnea'),
        ('Z01.419', 'GYN exam')
    ]
    diag_code, diag_desc = random.choice(diag_options)

    enc_date = datetime(2025, 11, 1) + timedelta(days=random.randint(0, 30))
    submitted_date = enc_date + timedelta(days=random.randint(1, 3))

    # Mock claim amounts
    allowed = round(billed * random.uniform(0.7, 0.95), 2)
    paid = 0.0  # Will be set after prediction

    encounter = {
        'Patient_ID': 1000 + i,
        'Encounter_ID': 2000 + i,
        'Full_Name': name,
        'DOB': dob.strftime('%Y-%m-%d'),
        'Age': age,
        'Gender': random.choice(['Male', 'Female']),
        'Race_Ethnicity': random.choice(['White', 'Black', 'Hispanic', 'Asian']),
        'Insurance': random.choice(['Blue Cross', 'UnitedHealth', 'Medicare', 'No Insurance', 'Medicaid']),
        'Encounter_Date': enc_date.strftime('%Y-%m-%d'),
        'Encounter_Type': random.choice(['Office Visit', 'Telehealth', 'Urgent Visit']),
        'Chief_Complaint': random.choice(['Cough', 'Fever', 'Annual checkup', 'Back pain', 'Follow-up']),
        'Provider': random.choice(['Dr. Patel', 'Dr. Smith', 'Dr. Johnson', 'NP Lee']),
        'BP': f"{random.randint(100,150)}/{random.randint(60,95)}",
        'Heart_Rate': random.randint(60, 110),
        'Temperature': round(random.uniform(98.0, 100.8), 1),
        'BMI': round(random.uniform(18.5, 40.0), 1),
        'Diagnosis_Code': diag_code,
        'Diagnosis_Description': diag_desc,
        'Medication': random.choice(['Atorvastatin 20mg', 'Lisinopril 10mg', 'Metformin 500mg', 'None']),
        'Allergies': random.choice(['None', 'Penicillin', 'Latex']),
        'CPT_Code': cpt,
        'CPT_Description': cpt_desc,
        'Billed_Amount': billed,
        # --- CLAIM FIELDS (REQUIRED BY YOUR APP) ---
        'CPT_Code_claim': cpt,
        'Billed_Amount_claim': billed,
        'Allowed_Amount': allowed,
        'Paid_Amount': paid,  # Will be updated after prediction
        'Claim_Submitted_Date': submitted_date.strftime('%Y-%m-%d'),
    }
    new_encounters.append(encounter)

# -------------------------------------------------
# Predict & Update Paid Amount
# -------------------------------------------------
predictions = []
for enc in new_encounters:
    row = pd.Series(enc)
    status, reason = predict_claim(row)
    enc['Predicted_Claim_Status'] = status
    enc['Prediction_Reason'] = reason
    enc['Paid_Amount'] = enc['Allowed_Amount'] if status == 'Approved' else 0.0
    predictions.append(enc)

# -------------------------------------------------
# Save Files
# -------------------------------------------------
df_full = pd.DataFrame(new_encounters)
df_pred = pd.DataFrame(predictions)

df_full.to_csv(NEW_FULL_FILE, index=False)
df_pred.to_csv(PREDICTIONS_FILE, index=False)

print(f"Generated 15 full encounters → {NEW_FULL_FILE}")
print(f"Predictions saved → {PREDICTIONS_FILE}")

print("\nSAMPLE (First 5):")
print(df_pred[['Full_Name', 'CPT_Code', 'Insurance', 'Predicted_Claim_Status', 'Paid_Amount']].head(5).to_string(index=False))