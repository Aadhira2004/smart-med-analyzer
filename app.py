import os
import re
import pytesseract
from flask import Flask, render_template, request, redirect, Response
from PIL import Image

app = Flask(__name__)

# Configuration for file uploads
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def analyze_text(text):
    """
    Processes extracted text to identify abnormal values.
    Analyzes 5 main health markers for clinical decision support.
    """
    results = []
    
    # 5 Main Analyzers: (Name, Regex Pattern, High Threshold, Unit, Health Context)
    biomarkers = [
        ("Diabetes (Glucose)", r'Glucose\s*[:|-]?\s*(\d+)', 100, "mg/dL", "Diabetes Risk"),
        ("Heart Health (Cholesterol)", r'Cholesterol\s*[:|-]?\s*(\d+)', 200, "mg/dL", "Cardiovascular Risk"),
        ("Kidney Function (Creatinine)", r'Creatinine\s*[:|-]?\s*(\d+\.?\d*)', 1.2, "mg/dL", "Renal Health"),
        ("Anemia Check (Hemoglobin)", r'Hemoglobin\s*[:|-]?\s*(\d+\.?\d*)', 13.0, "g/dL", "Blood Health"),
        ("Infection Marker (WBC)", r'WBC\s*[:|-]?\s*(\d+\.?\d*)', 11.0, "10^3/µL", "Immune Response")
    ]

    for name, pattern, threshold, unit, context in biomarkers:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            val = float(match.group(1))
            status = "⚠️ Abnormal" if val > threshold else "✅ Normal"
            results.append(f"<b>{name}:</b> {val} {unit} — {status} ({context})")
    
    if not results:
        results.append("No specific biomarkers detected. Please ensure the report scan is clear.")
    
    return results

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            return redirect(request.url)
        
        path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(path)

        # OCR: Extract text from image
        try:
            raw_text = pytesseract.image_to_string(Image.open(path))
            analysis = analyze_text(raw_text)
        except Exception as e:
            raw_text = "Error processing image."
            analysis = ["Could not perform analysis."]
        
        return render_template('index.html', text=raw_text, analysis=analysis)
    
    return render_template('index.html')

@app.route('/download', methods=['POST'])
def download():
    content = request.form.get('content')
    clean_content = content.replace('<b>', '').replace('</b>', '')
    return Response(
        clean_content,
        mimetype="text/plain",
        headers={"Content-disposition": "attachment; filename=medical_summary.txt"}
    )

if __name__ == '__main__':
    app.run(port=5001, debug=True)
