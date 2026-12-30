from services.ocr import extract_text


image_path = "sample.png"

try:
    text = extract_text(image_path)

    print("\n========== OCR RESULT ==========\n")
    print(text)
    print("\n================================")

except Exception as e:
    print("OCR Error:", e)