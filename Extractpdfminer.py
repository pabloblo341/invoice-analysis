import os
import fitz  # PyMuPDF
from pdfminer.high_level import extract_text as pdfminer_extract
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import json
import time
import config
from pydantic import BaseModel
from typing import Optional




# Configure ce chemin si nécessaire pour Tesseract sous Windows
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

poppler_path = config.POPPLER_PATH
tesseract_path = config.TESSERACT_PATH
pytesseract.pytesseract.tesseract_cmd = tesseract_path

class ExtractedText(BaseModel):
    filename: str
    filepath: str
    text: str
    method: str = None # If method is None the extraction failed


def extract_text_with_ocr(path):
    try:
        images = convert_from_path(path, poppler_path=poppler_path, dpi=300)
        text = ''
        for img in images:
            text += pytesseract.image_to_string(img, lang='eng+fra+spa')
        return text
    except Exception as e:
        return ''

def extract_text_with_pymupdf(path):
    try:
        doc = fitz.open(path)
        text = ''
        for page in doc:
            text += page.get_text()
        return text
    except Exception as e:
        print(f"Erreur avec PyMuPDF pour {path}: {e}")
        return ''

def extract_text_with_pdfminer(path):
    try:
        text = pdfminer_extract(path)
        return text
    except Exception as e:
        print(f"Erreur avec PDFMiner pour {path}: {e}")
        return ''

def extract_text_from_pdf(path):
    # 1. PyMuPDF
    text = extract_text_with_pymupdf(path)
    extraction_method = 'PyMuPDF'
    if not text.strip():
        text = extract_text_with_pdfminer(path)
        extraction_method = 'PDFMiner'
        if not text.strip():
            text = extract_text_with_ocr(path)
            extraction_method = 'OCR'
            if not text.strip():
                text = ""
                extraction_method = 'None'
    return text, extraction_method


def extract_multiple_invoices_more_complex(folder_path):
    structured_output = []

    for filename in os.listdir(folder_path):
        if filename.lower().endswith('.pdf'):
            file_path = os.path.join(folder_path, filename)
            text_facture, extraction_method = extract_text_from_pdf(file_path)
            print(f"Extraction de {filename} avec la méthode : {extraction_method}")

            structured_output.append(ExtractedText(
                filename=filename,
                filepath=file_path,
                text=text_facture,
                method=extraction_method
            ))
    return structured_output

def extract_multiple_invoices(folder_path):
    all_texts = {}
    empty_files = []

    for filename in os.listdir(folder_path):
        if filename.lower().endswith('.pdf'):
            file_path = os.path.join(folder_path, filename)

            # On suppose que cette fonction retourne : (texte, méthode)
            text_facture, extraction_method = extract_text_from_pdf(file_path)

            print(f"Extraction de {filename} avec la méthode : {extraction_method}")

            if not text_facture or text_facture.strip() == "":
                empty_files.append(filename)
            else:
                all_texts[filename] = text_facture

    return all_texts, empty_files


if __name__ == "__main__":
    # Exemple d'utilisation
    folder_path = 'C:/Users...'

    time_start = time.time()
    structured_output = extract_multiple_invoices_more_complex(folder_path)
    time_end = time.time()
    print(f"Temps d'extraction : {time_end - time_start:.2f} secondes")

    output_json_path = os.path.join(folder_path, "extractions.json")

    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump([obj.dict() for obj in structured_output], f, ensure_ascii=False, indent=2)

    print(f"✔️ Textes enregistrés dans : {output_json_path}")
