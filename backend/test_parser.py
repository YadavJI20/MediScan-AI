from services.ocr import extract_text
from services.medical_parser import extract_medical_information


image_path = "uploads/1/sample.png"

try:

    # OCR
    text = extract_text(image_path)

    print("\n========== OCR TEXT ==========\n")
    print(text)

    # Medical information extraction
    medical_data = extract_medical_information(text)

    print("\n====== MEDICAL INFORMATION ======\n")
    print(medical_data)

except Exception as e:

    print("Error:", e)