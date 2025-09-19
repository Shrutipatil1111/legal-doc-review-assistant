import pytesseract
from pdf2image import convert_from_path
import os

def ocr_pdf(pdf_path, language='eng'):
    images = convert_from_path(pdf_path)
    text = ''
    for img in images:
        text += pytesseract.image_to_string(img, lang=language)
    return text

def clean_text(text):
    import re
    text = re.sub(r'\n+', '\n', text)
    text = re.sub(r'\s{2,}', ' ', text)
    return text.strip()
