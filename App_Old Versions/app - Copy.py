import streamlit as st
import pandas as pd
import joblib
import random
from fpdf import FPDF
import io
import time
import uuid

# -------------------------------
# 🎨 Page Config and Styling
# -------------------------------
st.set_page_config(page_title="MedClaimIQ", page_icon="🧾", layout="wide")

st.markdown("""
    <style>
    .title {text-align: center; color: #2E86C1; font-size: 48px; font-weight: bold;}
    .subtitle {text-align: center; font-size: 20px; color: #555;}
    .stButton>button {background-color: #2E86C1; color: white; border-radius: 5px; padding: 0.5em 1em; font-weight: bold;}
    .stButton>button:hover {background-color: #1B4F72;}
    </style>
""", unsafe_allow_html=True)

st.markdown("<p class='title'>MedClaimIQ</p>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Predict Claim Denials + Generate Submission PDFs</p>", unsafe_allow_html=True)

# -------------------------------
# 📦 Load Model and Preprocessor
# -------------------------------
model = joblib.load("claims_model.pkl")
preprocessor = joblib.load("claims_preprocessor.pkl")

# -------------------------------
# 📄 PDF Generator
# -------------------------------
def generate_claim_pdf(row):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt="Claim Submission Document", ln=True, align="C")
    pdf.ln(10)
    fields = [
        ("Claim ID", row.get("Claim_ID", "")),
        ("Patient Name", row.get("Full_Name", "")),
        ("Gender", row.get("Gender", "")),
        ("Chief Complaint", row.get("Chief_Complaint", "")),
        ("Diagnosis", row.get("Diagnosis_Description", "")),
        ("Insurance", row.get("Insurance", "")),
        ("Provider", row.get("Provider", "")),
        ("CPT Code", row.get("CPT_Code_claim", "")),
        ("Billed Amount", row.get("Billed_Amount_claim", "")),
        ("Paid Amount", row.get("Paid_Amount", "")),
        ("ICD Code", row.get("Diagnosis_Code", "")),
        ("Status", "Approved")
    ]
    for label, value in fields:
        pdf.cell(0, 10, txt=f"{label}: {value}", ln=True)
    pdf_bytes = pdf.output(dest='S').encode('latin1')
    return io.BytesIO(pdf_bytes)

# -------------------------------
# 📁 Upload CSV
# -------------------------------
uploaded_file = st.file_uploader("📤 Upload merged encounters CSV", type=["csv"])

if uploaded_file:
    input_df = pd.read_csv(uploaded_file)

    # 🎭 Animated Text Reveal
    steps = [
        "🔍 Validating input...",
        "📊 Running predictions...",
        "🧠 Applying model...",
        "📄 Generating outputs...",
        "✅ Done!"
    ]
    placeholder = st.empty()
    for step in steps:
        placeholder.markdown(step)
        time.sleep(2)

    # 🔍 Predict
    feature_cols = [
        "Gender", "Race_Ethnicity", "Insurance", "Encounter_Type",
        "Chief_Complaint", "Diagnosis_Code", "CPT_Code_claim",
        "Billed_Amount_claim", "Allowed_Amount", "Paid_Amount",
        "Claim_Submitted_Date"
    ]
    missing = [col for col in feature_cols if col not in input_df.columns]
    if missing:
        st.error(f"Missing columns in uploaded file: {missing}")
    else:
        X_input = input_df[feature_cols]
        X_transformed = preprocessor.transform(X_input)
        predictions = model.predict(X_transformed)
        input_df["Prediction"] = predictions
        input_df["Predicted_Claim_Status"] = ["Denied ❌" if p == 1 else "Approved ✅" for p in predictions]

        # 🔧 Dummy denial reasons
        dummy_reasons = [
            "Missing documentation", "Incorrect billing code", "Service not covered",
            "Prior authorization not obtained", "Exceeded coverage limits",
            "Incomplete clinical notes", "Invalid diagnosis code", "Duplicate claim"
        ]
        input_df["Denial_Reason"] = [
            random.choice(dummy_reasons) if pred == 1 else ""
            for pred in input_df["Prediction"]
        ]

        # 🆕 Generate synthetic Claim_IDs for approved claims
        input_df["Claim_ID"] = [
            str(uuid.uuid4())[:8] if pred == 0 else ""
            for pred in input_df["Prediction"]
        ]

        # 📊 Show results
        st.write("### 🧾 Full Encounter Results with Predictions")
        st.dataframe(input_df, use_container_width=True)

        # 📄 PDF Downloads
        st.write("### 📄 Download Submission PDFs for Approved Claims")
        for idx, row in input_df.iterrows():
            if row["Prediction"] == 0:
                pdf_buffer = generate_claim_pdf(row)
                claim_id = row["Claim_ID"]
                st.download_button(
                    label=f"📄 Download PDF for Claim {claim_id}",
                    data=pdf_buffer,
                    file_name=f"claim_{claim_id}_submission.pdf",
                    mime="application/pdf"
                )

        # 📥 Download CSV
        st.write("### 📁 Download Results")
        csv_data = input_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Results as CSV",
            data=csv_data,
            file_name="claim_predictions_with_actions.csv",
            mime="text/csv"
        )