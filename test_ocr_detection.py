from services.id_validator import HAS_TESSERACT
import pytesseract
import os

print(f"HAS_TESSERACT: {HAS_TESSERACT}")
if HAS_TESSERACT:
    try:
        print(f"Version: {pytesseract.get_tesseract_version()}")
    except Exception as e:
        print(f"Error getting version: {e}")
else:
    print("Tesseract NOT detected by id_validator.py")
    # Check what pytesseract thinks
    try:
        ver = pytesseract.get_tesseract_version()
        print(f"But pytesseract.get_tesseract_version() returns: {ver}")
    except Exception as e:
        print(f"And pytesseract.get_tesseract_version() fails too: {e}")
