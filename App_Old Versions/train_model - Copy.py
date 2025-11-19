import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer

# 📥 Load datasets
claims_df = pd.read_csv("claims_500_encounters.csv")
ehr_df = pd.read_csv("ehr_encounters_500.csv")

# 🔗 Merge on Patient_ID and Encounter_ID
merged_df = pd.merge(claims_df, ehr_df, on=["Patient_ID", "Encounter_ID"], suffixes=("_claim", "_ehr"))

# 🎯 Target: Claim_Status (Approved = 0, Denied = 1)
merged_df["Target"] = merged_df["Claim_Status"].apply(lambda x: 1 if str(x).lower() == "denied" else 0)

# 🧹 Select features (based on actual column names after merge)
features = [
    "Gender", "Race_Ethnicity", "Insurance", "Encounter_Type",
    "Chief_Complaint", "Diagnosis_Code", "CPT_Code_claim",
    "Billed_Amount_claim", "Allowed_Amount", "Paid_Amount",
    "Claim_Submitted_Date"
]

# ✅ Check for missing columns
missing = [col for col in features if col not in merged_df.columns]
if missing:
    raise KeyError(f"Missing columns in merged data: {missing}")

X = merged_df[features]
y = merged_df["Target"]

# 🔄 Preprocessing
categorical = X.select_dtypes(include="object").columns.tolist()
numerical = X.select_dtypes(include="number").columns.tolist()

preprocessor = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical)
], remainder="passthrough")

# 🧠 Model pipeline
pipeline = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", RandomForestClassifier(n_estimators=100, random_state=42))
])

# 🚀 Train and save
pipeline.fit(X, y)
joblib.dump(pipeline.named_steps["classifier"], "claims_model.pkl")
joblib.dump(preprocessor, "claims_preprocessor.pkl")
print("✅ Model and preprocessor saved.")