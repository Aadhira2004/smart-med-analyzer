import streamlit as st
import pytesseract
from PIL import Image
import re

# Page Config
st.set_page_config(page_title="Smart Medical Analyzer", layout="wide")

# Professional UI Header
st.title("🩺 Smart Medical Report Analyzer")
st.markdown("### OCR and AI Clinical Decision Support")
st.info("Project by Suraj J & Aslin J | Guided by MRS.DHANEES SURYA JENIFER K")

# Sidebar for instructions
with st.sidebar:
    st.header("How to use")
    st.write("1. Upload a clear image of a medical report.")
    st.write("2. The system will extract text using OCR.")
    st.write("3. AI will identify abnormal values.")

# File Uploader
uploaded_file = st.file_uploader("Upload Medical Report (JPG/PNG)", type=["jpg", "png", "jpeg"])

if uploaded_file is not None:
    # Display the uploaded image
    image = Image.open(uploaded_file)
    st.image(image, caption='Uploaded Report', width=400)
    
    # 1. OCR Extraction (Processing Layer)
    with st.spinner('Extracting clinical data using OCR...'):
        try:
            raw_text = pytesseract.image_to_string(image)
        except Exception as e:
            st.error("OCR Error: Ensure Tesseract is installed in packages.txt")
            raw_text = ""

    if raw_text:
        # 2. AI Analysis Logic (5 Main Analyzers)
        biomarkers = [
            ("Diabetes (Glucose)", r'Glucose\s*[:|-]?\s*(\d+)', 100, "mg/dL"),
            ("Heart Health (Cholesterol)", r'Cholesterol\s*[:|-]?\s*(\d+)', 200, "mg/dL"),
            ("Kidney Function (Creatinine)", r'Creatinine\s*[:|-]?\s*(\d+\.?\d*)', 1.2, "mg/dL"),
            ("Anemia Check (Hemoglobin)", r'Hemoglobin\s*[:|-]?\s*(\d+\.?\d*)', 13.0, "g/dL"),
            ("Infection Marker (WBC)", r'WBC\s*[:|-]?\s*(\d+\.?\d*)', 11.0, "10^3/µL")
        ]

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("📊 AI Diagnostic Summary")
            analysis_summary = []
            for name, pattern, threshold, unit in biomarkers:
                match = re.search(pattern, raw_text, re.IGNORECASE)
                if match:
                    val = float(match.group(1))
                    if val > threshold:
                        msg = f"❌ {name}: {val} {unit} — ABNORMAL"
                        st.error(msg)
                    else:
                        msg = f"✅ {name}: {val} {unit} — NORMAL"
                        st.success(msg)
                    analysis_summary.append(msg)
            
            if not analysis_summary:
                st.warning("No specific biomarkers detected in the text.")
            else:
                # Download Button for Summary
                summary_text = "\n".join(analysis_summary)
                st.download_button("📥 Download Analysis Summary", summary_text, file_name="medical_summary.txt")

        with col2:
            st.subheader("📄 Extracted Clinical Data")
            st.code(raw_text)

st.divider()
st.caption("Rohini College of Engineering and Technology - Department of BME")
