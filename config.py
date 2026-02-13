from pathlib import Path

DEBUG = False
PORT = 8000
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "database"
PATIENT_FILE = DATA_DIR / "patients.json"

FILE_PATH = Path.joinpath(BASE_DIR, PATIENT_FILE)

if DEBUG:
    print("DEBUG: ", FILE_PATH)
