import os
from dotenv import load_dotenv

# Charger le fichier .env
load_dotenv(override=True)

# Lire la variable d'environnement
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

"""
# Chemins relatifs aux outils d'extraction OCR et PDF
POPPLER_PATH = r"C:/Users/Pablo Larrieu/Documents/Crewai_Tests/Invoice_Extraction/poppler-24.08.0/Library/bin"
TESSERACT_PATH = r"C:/Users/Pablo Larrieu/Documents/Crewai_Tests/Invoice_Extraction/Tessaract/tesseract.exe"
"""

#chemins dans le fichier .env pour recuperer le PATH si il existe et sinon mettre le chemin par defaut pour Docker
POPPLER_PATH = os.getenv("POPPLER_PATH", "/usr/bin")
TESSERACT_PATH = os.getenv("TESSERACT_PATH", "/usr/bin/tesseract")


OPENAI_MODEL_NAME = "gpt-4o-mini"
OPENAI_TEMPERATURE = 0

VERBOSE = True
CREW_MAX_RETRIES = 3  # Limite le nombre de tentatives de réexécution

if __name__ == "__main__":
    # Verifier les chemins
    print(f"Chemin Poppler: {POPPLER_PATH}")
    print(f"Chemin Tesseract: {TESSERACT_PATH}")
    
    # Vérifier si la clé API est chargée
    print(f"Ma clé API est : {OPENAI_API_KEY}")
    if OPENAI_API_KEY is None:
        raise ValueError("La clé API OpenAI n'est pas définie dans le fichier .env")

