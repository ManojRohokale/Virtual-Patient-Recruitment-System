import os
from pathlib import Path

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', 'Manoj#3401'),  # Change this!
    'database': os.getenv('DB_NAME', 'virtual_patient_recruitment'),
    'autocommit': True,
    'charset': 'utf8mb4'
}

# ML Models paths
BASE_DIR = Path(__file__).parent
MODEL_PATHS = {
    'hypertension': BASE_DIR / 'ml_models' / 'hypertension_model.pkl',
    'arthritis': BASE_DIR / 'ml_models' / 'arthritis_model.pkl',
    'migraine': BASE_DIR / 'ml_models' / 'migraine_model.pkl',
    'phase1': BASE_DIR / 'ml_models' / 'phase1_model.pkl'
}

# Create ml_models directory if it doesn't exist
MODEL_PATHS['hypertension'].parent.mkdir(exist_ok=True)
