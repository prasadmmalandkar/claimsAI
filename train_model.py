import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer

# 📥 Load datasets from /data
claims_df = pd.read_csv("data/claims_500_encounters.csv")
ehr_df = pd.read_csv("data/ehr_encounters_500.csv")

# 🔗 Merge on Patient_ID and Encounter_ID
merged_df = pd.merge(claims_df, ehr_df, on=["Patient_ID", "Encounter_ID"], suffixes=("_claim", "_ehr"))

# 🎯 Target: Claim_Status (Approved = 0, Denied = 1)
merged_df["Target"] = merged_df["Claim_Status"].apply(lambda x: 1 if str(x).lower() == "denied" else 0)

# 🧹 Select features
features = [
    "Gender", "Race_Ethnicity", "Insurance", "Encounter_Type",
    "Chief_Complaint", "Diagnosis_Code", "CPT_Code_claim",
    "Billed_Amount_claim", "Allowed_Amount", "Paid_Amount"
]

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

# 🚀 Train and save to /AIML-models
pipeline.fit(X, y)
joblib.dump(pipeline.named_steps["classifier"], "AIML-models/claims_model.pkl")
joblib.dump(preprocessor, "AIML-models/claims_preprocessor.pkl")
print("✅ Model and preprocessor saved to AIML-models/")