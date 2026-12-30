"""Offline regression tests for medicine dates and prescription parsing."""
import unittest
from services.medicine_parser import parse_medicine
from services.medical_parser import extract_medical_information

class MedicineParserTests(unittest.TestCase):
    def test_month_year_mfg_exp(self):
        data = parse_medicine("PARACETAMOL 500 mg\nMFG: 08 / 2025\nEXP: 10/2026\nBatch No: AB123")
        self.assertEqual(data["manufacturing_date"], "08/2025")
        self.assertEqual(data["expiry_date"], "10/2026")
        self.assertEqual(data["batch_number"], "AB123")

    def test_full_dates(self):
        data = parse_medicine("MFD: 15/08/2025\nEXP DATE: 15/08/2027")
        self.assertEqual(data["manufacturing_date"], "15/08/2025")
        self.assertEqual(data["expiry_date"], "15/08/2027")

    def test_labels_and_name(self):
        data = parse_medicine("Product Name: Paracetamol\nComposition: Paracetamol IP\nManufacturer: Demo Pharma\nMFG 08/2025\nEXP 10/2026")
        self.assertEqual(data["medicine_name"], "Paracetamol")
        self.assertEqual(data["manufacturer"], "Demo Pharma")
        self.assertEqual(data["expiry_date"], "10/2026")

class PrescriptionParserTests(unittest.TestCase):
    def test_patient_date_and_medicine(self):
        text = "Patient Name: Rahul Sharma\nPrescription Date: 12/10/2026\n1. Paracetamol 500 mg"
        data = extract_medical_information(text)
        self.assertEqual(data["patient_name"], "Rahul Sharma")
        self.assertEqual(data["date"], "12/10/2026")
        self.assertTrue(any(m["name"].lower() == "paracetamol" for m in data["medicines"]))

if __name__ == "__main__":
    unittest.main()
