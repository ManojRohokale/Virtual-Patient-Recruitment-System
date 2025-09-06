from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import pandas as pd
import pickle
import os
import json
from datetime import datetime
import traceback
from config import DB_CONFIG, MODEL_PATHS

app = Flask(__name__)
CORS(app)

# Load ML models - Clean approach
MODELS = {}

def load_models():
    """Load all ML models on startup"""
    global MODELS
    for model_name, path in MODEL_PATHS.items():
        if os.path.exists(path):
            try:
                with open(path, 'rb') as f:
                    MODELS[model_name] = pickle.load(f)
                print(f"✓ Loaded {model_name} model successfully")
            except Exception as e:
                print(f"❌ Error loading {model_name}: {e}")
        else:
            print(f"⚠ Warning: {model_name} model file not found at {path}")
    
    print(f"📊 Total models loaded: {len(MODELS)}")
    return len(MODELS)

def get_db_connection():
    """Get database connection"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        if conn.is_connected():
            return conn
        else:
            print("❌ Database connection failed")
            return None
    except mysql.connector.Error as err:
        print(f"❌ Database connection error: {err}")
        return None

def filter_features_for_model(input_data, model_name):
    """
    Filter input data to only include features required by the specific ML model.
    Handles case variations, extra columns, and missing values.
    """
    import pandas as pd
    
    # Define exact features required by each model (based on your specifications)
    model_features = {
        'hypertension': [
            'age', 'gender', 'bmi', 'glucose', 'lifestyle_risk', 'stress_level',
            'systolic_bp', 'diastolic_bp', 'cholesterol_total', 'comorbidities', 'consent'
        ],
        'arthritis': [
            'age', 'years_since_diagnosis', 'tender_joint_count', 'swollen_joint_count',
            'crp_level', 'patient_pain_score', 'egfr', 'on_biologic_dmards', 'has_hepatitis'
        ],
        'migraine': [
            'age', 'migraine_frequency', 'previous_medication_failures', 'liver_enzyme_level',
            'has_aura', 'chronic_kidney_disease', 'on_anticoagulants', 'sleep_disorder',
            'depression', 'caffeine_intake'
        ],
        'phase1': [
            'age', 'sex', 'weight_kg', 'height_cm', 'bmi', 'cohort',
            'alt', 'creatinine', 'sbp', 'dbp', 'hr', 'temp_c', 'adverse_event'
        ]
    }
    
    required_features = model_features.get(model_name)
    if not required_features:
        raise ValueError(f"Unknown model name: {model_name}")
    
    # Create mapping from various possible input names to standardized feature names
    feature_mappings = {
        # Age variations
        'age': ['age', 'Age', 'AGE', 'patient_age'],
        # Gender variations
        'gender': ['gender', 'Gender', 'GENDER', 'sex', 'Sex', 'SEX'],
        # BMI variations
        'bmi': ['bmi', 'BMI', 'body_mass_index', 'Body_Mass_Index'],
        # Glucose variations
        'glucose': ['glucose', 'Glucose', 'GLUCOSE', 'blood_glucose', 'Blood_Glucose'],
        # Lifestyle Risk
        'lifestyle_risk': ['lifestyle_risk', 'Lifestyle_Risk', 'lifestyle_risk_level'],
        # Stress Level
        'stress_level': ['stress_level', 'Stress_Level', 'stress'],
        # Blood Pressure
        'systolic_bp': ['systolic_bp', 'Systolic_BP', 'sbp', 'SBP', 'systolic'],
        'diastolic_bp': ['diastolic_bp', 'Diastolic_BP', 'dbp', 'DBP', 'diastolic'],
        # Cholesterol
        'cholesterol_total': ['cholesterol_total', 'Cholesterol_Total', 'total_cholesterol'],
        # Comorbidities
        'comorbidities': ['comorbidities', 'Comorbidities', 'comorbidity_count'],
        # Consent
        'consent': ['consent', 'Consent', 'CONSENT'],
        
        # Arthritis specific
        'years_since_diagnosis': ['years_since_diagnosis', 'Years_Since_Diagnosis'],
        'tender_joint_count': ['tender_joint_count', 'Tender_Joint_Count'],
        'swollen_joint_count': ['swollen_joint_count', 'Swollen_Joint_Count'],
        'crp_level': ['crp_level', 'CRP_Level', 'crp', 'CRP'],
        'patient_pain_score': ['patient_pain_score', 'Patient_Pain_Score', 'pain_score'],
        'egfr': ['egfr', 'eGFR', 'EGFR'],
        'on_biologic_dmards': ['on_biologic_dmards', 'On_Biologic_DMARDs', 'biologic_dmards'],
        'has_hepatitis': ['has_hepatitis', 'Has_Hepatitis', 'hepatitis'],
        
        # Migraine specific
        'migraine_frequency': ['migraine_frequency', 'Migraine_Frequency'],
        'previous_medication_failures': ['previous_medication_failures', 'Previous_Medication_Failures'],
        'liver_enzyme_level': ['liver_enzyme_level', 'Liver_Enzyme_Level'],
        'has_aura': ['has_aura', 'Has_Aura', 'aura'],
        'chronic_kidney_disease': ['chronic_kidney_disease', 'Chronic_Kidney_Disease'],
        'on_anticoagulants': ['on_anticoagulants', 'On_Anticoagulants'],
        'sleep_disorder': ['sleep_disorder', 'Sleep_Disorder'],
        'depression': ['depression', 'Depression'],
        'caffeine_intake': ['caffeine_intake', 'Caffeine_Intake'],
        
        # Phase1 specific
        'sex': ['sex', 'Sex', 'SEX', 'gender', 'Gender'],
        'weight_kg': ['weight_kg', 'Weight_kg', 'weight', 'Weight'],
        'height_cm': ['height_cm', 'Height_cm', 'height', 'Height'],
        'cohort': ['cohort', 'Cohort'],
        'alt': ['alt', 'ALT'],
        'creatinine': ['creatinine', 'Creatinine'],
        'hr': ['hr', 'HR', 'heart_rate', 'Heart_Rate'],
        'temp_c': ['temp_c', 'Temp_C', 'temperature', 'Temperature'],
        'adverse_event': ['adverse_event', 'Adverse_Event', 'AdverseEvent']
    }
    
    # Find matching values for each required feature
    filtered_data = {}
    
    for feature in required_features:
        value = None
        possible_keys = feature_mappings.get(feature, [feature])
        
        # Try to find the feature in input data with different naming conventions
        for possible_key in possible_keys:
            if possible_key in input_data:
                value = input_data[possible_key]
                break
        
        # Handle missing values with appropriate defaults
        if value is None or (isinstance(value, float) and pd.isna(value)):
            # Set defaults based on feature type
            if feature in ['gender', 'consent']:
                value = 'Male' if feature == 'gender' else 'Yes'
            elif feature in ['sex']:
                value = 0  # 0 for male, 1 for female
            elif feature in ['on_biologic_dmards', 'has_hepatitis', 'has_aura', 
                           'chronic_kidney_disease', 'on_anticoagulants', 'sleep_disorder', 
                           'depression', 'adverse_event']:
                value = 0  # Binary features default to 0 (No)
            else:
                value = 0  # Numeric features default to 0
            
            print(f"⚠️ Missing feature '{feature}' for {model_name}, using default: {value}")
        
        filtered_data[feature] = value
    
    print(f"🔍 Filtered {len(filtered_data)} features for {model_name}: {list(filtered_data.keys())}")
    return filtered_data

def predict_eligibility(model_name, features):
    """Predict eligibility using the specified model with proper column names and data types"""
    if model_name not in MODELS:
        print(f"❌ Model {model_name} not found in loaded models")
        return 'Ineligible'
    
    try:
        # Filter features to only include what the model expects
        filtered_features = filter_features_for_model(features, model_name)
        
        print(f"🔍 Original features count: {len(features)}")
        print(f"🔍 Filtered features count: {len(filtered_features)}")
        print(f"🔍 Filtered features: {list(filtered_features.keys())}")
        
        # Create DataFrame with model-specific column names and data types
        if model_name == 'hypertension':
            # Hypertension model expects title case columns
            feature_df = pd.DataFrame([{
                'Age': int(filtered_features['age']),
                'Gender': str(filtered_features['gender']),
                'BMI': float(filtered_features['bmi']),
                'Glucose': float(filtered_features['glucose']),
                'Lifestyle_Risk': int(filtered_features['lifestyle_risk']),
                'Stress_Level': int(filtered_features['stress_level']),
                'Systolic_BP': int(filtered_features['systolic_bp']),
                'Diastolic_BP': int(filtered_features['diastolic_bp']),
                'Cholesterol_Total': float(filtered_features['cholesterol_total']),
                'Comorbidities': int(filtered_features['comorbidities']),
                'Consent': str(filtered_features['consent'])
            }])
            
        elif model_name == 'arthritis':
            # Arthritis model expects title case columns
            feature_df = pd.DataFrame([{
                'Age': int(filtered_features['age']),
                'Years_Since_Diagnosis': float(filtered_features['years_since_diagnosis']),
                'Tender_Joint_Count': int(filtered_features['tender_joint_count']),
                'Swollen_Joint_Count': int(filtered_features['swollen_joint_count']),
                'CRP_Level': float(filtered_features['crp_level']),
                'Patient_Pain_Score': int(filtered_features['patient_pain_score']),
                'eGFR': float(filtered_features['egfr']),
                'On_Biologic_DMARDs': int(filtered_features['on_biologic_dmards']),
                'Has_Hepatitis': int(filtered_features['has_hepatitis'])
            }])
            
        elif model_name == 'migraine':
            # Migraine model expects title case columns
            feature_df = pd.DataFrame([{
                'Age': int(filtered_features['age']),
                'Migraine_Frequency': int(filtered_features['migraine_frequency']),
                'Previous_Medication_Failures': int(filtered_features['previous_medication_failures']),
                'Liver_Enzyme_Level': float(filtered_features['liver_enzyme_level']),
                'Has_Aura': int(filtered_features['has_aura']),
                'Chronic_Kidney_Disease': int(filtered_features['chronic_kidney_disease']),
                'On_Anticoagulants': int(filtered_features['on_anticoagulants']),
                'Sleep_Disorder': int(filtered_features['sleep_disorder']),
                'Depression': int(filtered_features['depression']),
                'Caffeine_Intake': int(filtered_features['caffeine_intake'])
            }])
            
        elif model_name == 'phase1':
            # Phase1 model uses XGBoost - requires numeric encoding of categorical variables
            
            # Convert Sex: M/Male/0 -> 0, F/Female/1 -> 1
            sex_value = str(filtered_features['sex']).upper()
            if sex_value in ['F', 'FEMALE', '1']:
                sex_numeric = 1
            else:
                sex_numeric = 0
            
            # Convert Cohort: handle various string formats
            cohort_value = str(filtered_features['cohort']).lower()
            cohort_mapping = {
                'placebo': 0, 'dose_1': 1, 'dose_2': 2, 'dose_3': 3,
                'treatment': 1, 'control': 0, 'dose1': 1, 'dose2': 2, 'dose3': 3
            }
            try:
                # Try to convert to int first (if already numeric)
                cohort_numeric = int(float(filtered_features['cohort']))
            except (ValueError, TypeError):
                # If string, use mapping
                cohort_numeric = cohort_mapping.get(cohort_value, 0)
            
            # Convert AdverseEvent: handle various formats
            adverse_value = str(filtered_features['adverse_event']).lower()
            if adverse_value in ['yes', 'true', '1', 'y']:
                adverse_numeric = 1
            else:
                try:
                    adverse_numeric = int(float(filtered_features['adverse_event']))
                except (ValueError, TypeError):
                    adverse_numeric = 0
            
            feature_df = pd.DataFrame([{
                'age': float(filtered_features['age']),
                'sex': sex_numeric,
                'weight_kg': float(filtered_features['weight_kg']),
                'height_cm': float(filtered_features['height_cm']),
                'bmi': float(filtered_features['bmi']),
                'cohort': cohort_numeric,
                'alt': float(filtered_features['alt']),
                'creatinine': float(filtered_features['creatinine']),
                'sbp': float(filtered_features['sbp']),
                'dbp': float(filtered_features['dbp']),
                'hr': float(filtered_features['hr']),
                'temp_c': float(filtered_features['temp_c']),
                'adverse_event': adverse_numeric
            }])
        else:
            # Fallback: create DataFrame with filtered features
            feature_df = pd.DataFrame([filtered_features])
        
        print(f"🔍 DataFrame columns: {feature_df.columns.tolist()}")
        print(f"🔍 DataFrame dtypes: {feature_df.dtypes.to_dict()}")
        print(f"🔍 DataFrame values: {feature_df.values.tolist()}")
        
        model = MODELS[model_name]
        prediction = model.predict(feature_df)[0]
        result = 'Eligible' if prediction == 1 else 'Ineligible'
        
        print(f"✓ Prediction for {model_name}: {result}")
        return result
        
    except Exception as e:
        print(f"❌ Prediction error for {model_name}: {e}")
        traceback.print_exc()
        return 'Ineligible'

@app.route('/')
def home():
    return jsonify({
        "message": "Virtual Patient Recruitment API",
        "status": "running",
        "loaded_models": list(MODELS.keys()),
        "models_count": len(MODELS),
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/trials', methods=['GET'])
def get_trials():
    """Get available trial types"""
    trials = [
        {"id": "hypertension", "name": "Hypertension Trial", "description": "Clinical trial for hypertension treatment"},
        {"id": "arthritis", "name": "Arthritis Trial", "description": "Rheumatoid arthritis treatment study"},
        {"id": "migraine", "name": "Migraine Trial", "description": "Migraine prevention medication trial"},
        {"id": "phase1", "name": "Phase 1 Trial", "description": "Phase 1 safety and dosage study"}
    ]
    return jsonify(trials)

@app.route('/api/trial-fields/<trial_type>', methods=['GET'])
def get_trial_fields(trial_type):
    """Get form fields for specific trial type"""
    fields = {
        'hypertension': [
            {"name": "age", "type": "number", "label": "Age (25-80)", "min": 25, "max": 80, "required": True},
            {"name": "gender", "type": "select", "label": "Gender", "options": ["Male", "Female"], "required": True},
            {"name": "bmi", "type": "number", "label": "BMI (18-45)", "min": 18, "max": 45, "step": 0.1, "required": True},
            {"name": "glucose", "type": "number", "label": "Blood Glucose (70-250 mg/dL)", "min": 70, "max": 250, "required": True},
            {"name": "lifestyle_risk", "type": "select", "label": "Lifestyle Risk", "options": [
                {"value": 0, "label": "Low Risk"}, 
                {"value": 1, "label": "Medium Risk"}, 
                {"value": 2, "label": "High Risk"}
            ], "required": True},
            {"name": "stress_level", "type": "number", "label": "Stress Level (1-10)", "min": 1, "max": 10, "required": True},
            {"name": "systolic_bp", "type": "number", "label": "Systolic BP (100-200)", "min": 100, "max": 200, "required": True},
            {"name": "diastolic_bp", "type": "number", "label": "Diastolic BP (60-120)", "min": 60, "max": 120, "required": True},
            {"name": "cholesterol_total", "type": "number", "label": "Total Cholesterol (150-300)", "min": 150, "max": 300, "required": True},
            {"name": "comorbidities", "type": "select", "label": "Comorbidities Count", "options": [
                {"value": 0, "label": "None"}, 
                {"value": 1, "label": "One"}, 
                {"value": 2, "label": "Two"}, 
                {"value": 3, "label": "Three or more"}
            ], "required": True},
            {"name": "consent", "type": "select", "label": "Consent to Participate", "options": [
                {"value": "Yes", "label": "Yes"}, 
                {"value": "No", "label": "No"}
            ], "required": True}
        ],
        'arthritis': [
            {"name": "age", "type": "number", "label": "Age (years)", "required": True},
            {"name": "years_since_diagnosis", "type": "number", "label": "Years Since Diagnosis", "required": True},
            {"name": "tender_joint_count", "type": "number", "label": "Tender Joint Count (0-28)", "min": 0, "max": 28, "required": True},
            {"name": "swollen_joint_count", "type": "number", "label": "Swollen Joint Count (0-28)", "min": 0, "max": 28, "required": True},
            {"name": "crp_level", "type": "number", "label": "CRP Level (mg/L)", "step": 0.1, "required": True},
            {"name": "patient_pain_score", "type": "number", "label": "Pain Score (0-10)", "min": 0, "max": 10, "required": True},
            {"name": "egfr", "type": "number", "label": "eGFR (mL/min/1.73m²)", "step": 0.1, "required": True},
            {"name": "on_biologic_dmards", "type": "select", "label": "On Biologic DMARDs", "options": [
                {"value": 1, "label": "Yes"}, 
                {"value": 0, "label": "No"}
            ], "required": True},
            {"name": "has_hepatitis", "type": "select", "label": "Has Hepatitis", "options": [
                {"value": 1, "label": "Yes"}, 
                {"value": 0, "label": "No"}
            ], "required": True}
        ],
        'migraine': [
            {"name": "age", "type": "number", "label": "Age (18-65)", "min": 18, "max": 65, "required": True},
            {"name": "migraine_frequency", "type": "number", "label": "Migraine Frequency (attacks/month)", "min": 0, "max": 20, "required": True},
            {"name": "previous_medication_failures", "type": "number", "label": "Previous Medication Failures (0-5)", "min": 0, "max": 5, "required": True},
            {"name": "liver_enzyme_level", "type": "number", "label": "Liver Enzyme Level (10-100 U/L)", "min": 10, "max": 100, "required": True},
            {"name": "has_aura", "type": "select", "label": "Has Aura", "options": [
                {"value": 1, "label": "Yes"}, 
                {"value": 0, "label": "No"}
            ], "required": True},
            {"name": "chronic_kidney_disease", "type": "select", "label": "Chronic Kidney Disease", "options": [
                {"value": 1, "label": "Yes"}, 
                {"value": 0, "label": "No"}
            ], "required": True},
            {"name": "on_anticoagulants", "type": "select", "label": "On Anticoagulants", "options": [
                {"value": 1, "label": "Yes"}, 
                {"value": 0, "label": "No"}
            ], "required": True},
            {"name": "sleep_disorder", "type": "select", "label": "Sleep Disorder", "options": [
                {"value": 1, "label": "Yes"}, 
                {"value": 0, "label": "No"}
            ], "required": True},
            {"name": "depression", "type": "select", "label": "Depression", "options": [
                {"value": 1, "label": "Yes"}, 
                {"value": 0, "label": "No"}
            ], "required": True},
            {"name": "caffeine_intake", "type": "number", "label": "Caffeine Intake (cups/day)", "min": 0, "max": 10, "required": True}
        ],
        'phase1': [
            {"name": "age", "type": "number", "label": "Age (years)", "required": True},
            {"name": "sex", "type": "select", "label": "Sex", "options": [
                {"value": 0, "label": "Male"}, 
                {"value": 1, "label": "Female"}
            ], "required": True},
            {"name": "weight_kg", "type": "number", "label": "Weight (kg)", "step": 0.1, "required": True},
            {"name": "height_cm", "type": "number", "label": "Height (cm)", "step": 0.1, "required": True},
            {"name": "bmi", "type": "number", "label": "BMI", "step": 0.1, "required": True},
            {"name": "cohort", "type": "select", "label": "Cohort", "options": [
                {"value": 0, "label": "Placebo"}, 
                {"value": 1, "label": "Treatment"}
            ], "required": True},
            {"name": "alt", "type": "number", "label": "ALT", "step": 0.1, "required": True},
            {"name": "creatinine", "type": "number", "label": "Creatinine", "step": 0.1, "required": True},
            {"name": "sbp", "type": "number", "label": "Systolic BP", "required": True},
            {"name": "dbp", "type": "number", "label": "Diastolic BP", "required": True},
            {"name": "hr", "type": "number", "label": "Heart Rate", "required": True},
            {"name": "temp_c", "type": "number", "label": "Temperature (°C)", "step": 0.1, "required": True},
            {"name": "adverse_event", "type": "select", "label": "Adverse Event", "options": [
                {"value": 1, "label": "Yes"}, 
                {"value": 0, "label": "No"}
            ], "required": True}
        ]
    }
    
    if trial_type not in fields:
        return jsonify({"error": "Invalid trial type"}), 400
    
    return jsonify(fields[trial_type])

def execute_query(trial_type, patient_data, eligibility, source):
    """Execute database query for different trial types"""
    table_queries = {
        'hypertension': {
            'query': """
                INSERT INTO hypertension_patients
                (age, gender, bmi, glucose, lifestyle_risk, stress_level, systolic_bp,
                diastolic_bp, cholesterol_total, comorbidities, consent, eligibility, source)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            'values': (
                int(patient_data.get('age', 0)), patient_data.get('gender', ''), float(patient_data.get('bmi', 0)),
                float(patient_data.get('glucose', 0)), int(patient_data.get('lifestyle_risk', 0)),
                int(patient_data.get('stress_level', 0)), int(patient_data.get('systolic_bp', 0)),
                int(patient_data.get('diastolic_bp', 0)), float(patient_data.get('cholesterol_total', 0)),
                int(patient_data.get('comorbidities', 0)), patient_data.get('consent', 'No'), eligibility, source
            )
        },
        'arthritis': {
            'query': """
                INSERT INTO arthritis_patients
                (age, years_since_diagnosis, tender_joint_count, swollen_joint_count, crp_level,
                patient_pain_score, egfr, on_biologic_dmards, has_hepatitis, eligibility, source)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            'values': (
                int(patient_data.get('age', 0)), float(patient_data.get('years_since_diagnosis', 0)),
                int(patient_data.get('tender_joint_count', 0)), int(patient_data.get('swollen_joint_count', 0)),
                float(patient_data.get('crp_level', 0)), int(patient_data.get('patient_pain_score', 0)),
                float(patient_data.get('egfr', 0)), int(patient_data.get('on_biologic_dmards', 0)),
                int(patient_data.get('has_hepatitis', 0)), eligibility, source
            )
        },
        'migraine': {
            'query': """
                INSERT INTO migraine_patients
                (age, migraine_frequency, previous_medication_failures, liver_enzyme_level,
                has_aura, chronic_kidney_disease, on_anticoagulants, sleep_disorder,
                depression, caffeine_intake, eligibility, source)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            'values': (
                int(patient_data.get('age', 0)), int(patient_data.get('migraine_frequency', 0)),
                int(patient_data.get('previous_medication_failures', 0)), float(patient_data.get('liver_enzyme_level', 0)),
                int(patient_data.get('has_aura', 0)), int(patient_data.get('chronic_kidney_disease', 0)),
                int(patient_data.get('on_anticoagulants', 0)), int(patient_data.get('sleep_disorder', 0)),
                int(patient_data.get('depression', 0)), int(patient_data.get('caffeine_intake', 0)), eligibility, source
            )
        },
        'phase1': {
            'query': """
                INSERT INTO phase1_patients
                (age, sex, weight_kg, height_cm, bmi, cohort, alt, creatinine,
                sbp, dbp, hr, temp_c, adverse_event, eligibility, source)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            'values': (
                int(patient_data.get('age', 0)), int(patient_data.get('sex', 0)), float(patient_data.get('weight_kg', 0)),
                float(patient_data.get('height_cm', 0)), float(patient_data.get('bmi', 0)), int(patient_data.get('cohort', 0)),
                float(patient_data.get('alt', 0)), float(patient_data.get('creatinine', 0)), int(patient_data.get('sbp', 0)),
                int(patient_data.get('dbp', 0)), int(patient_data.get('hr', 0)), float(patient_data.get('temp_c', 0)),
                int(patient_data.get('adverse_event', 0)), eligibility, source
            )
        }
    }
    
    return table_queries.get(trial_type, {})

@app.route('/api/patient/apply', methods=['POST'])
def patient_apply():
    """Handle patient application"""
    try:
        print("📥 Received patient application request")
        data = request.json
        trial_type = data.get('trial_type')
        patient_data = data.get('patient_data')
        
        print(f"🔍 Trial type: {trial_type}")
        print(f"🔍 Patient data: {patient_data}")
        
        if not trial_type or not patient_data:
            return jsonify({"error": "Missing trial_type or patient_data"}), 400
        
        # Predict eligibility
        eligibility = predict_eligibility(trial_type, patient_data)
        print(f"🔍 Predicted eligibility: {eligibility}")
        
        # Store in database
        conn = get_db_connection()
        if not conn:
            return jsonify({"error": "Database connection failed"}), 500
            
        cursor = conn.cursor()
        
        # Get query and values for specific trial type
        table_config = execute_query(trial_type, patient_data, eligibility, 'Patient')
        if not table_config:
            return jsonify({"error": f"Unsupported trial type: {trial_type}"}), 400
            
        query = table_config['query']
        values = table_config['values']
        
        cursor.execute(query, values)
        patient_id = cursor.lastrowid
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print(f"✅ Successfully stored patient {patient_id} with eligibility: {eligibility}")
        
        return jsonify({
            "patient_id": patient_id,
            "eligibility": eligibility,
            "message": f"Application submitted successfully. You are {eligibility.lower()}.",
            "trial_type": trial_type
        })
        
    except Exception as e:
        print(f"❌ Error in patient_apply: {e}")
        traceback.print_exc()
        return jsonify({"error": "Internal server error"}), 500

@app.route('/api/organization/upload', methods=['POST'])
def organization_upload():
    """Handle bulk file upload from organization"""
    try:
        print("📥 Received bulk upload request")
        
        # Check if file is present
        if 'file' not in request.files:
            print("❌ No file in request")
            return jsonify({"error": "No file uploaded"}), 400
        
        file = request.files['file']
        trial_type = request.form.get('trial_type')
        
        print(f"🔍 File: {file.filename}")
        print(f"🔍 Trial type: {trial_type}")
        
        if not trial_type:
            print("❌ No trial type specified")
            return jsonify({"error": "Trial type not specified"}), 400
            
        if not file or not file.filename:
            print("❌ No file selected")
            return jsonify({"error": "No file selected"}), 400
        
        # Read file
        try:
            print("📖 Reading uploaded file...")
            if file.filename.endswith('.csv'):
                df = pd.read_csv(file)
            elif file.filename.endswith('.xlsx') or file.filename.endswith('.xls'):
                df = pd.read_excel(file)
            else:
                return jsonify({"error": "Unsupported file format. Use CSV or Excel."}), 400
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            return jsonify({"error": f"Failed to read file: {str(e)}"}), 400
        
        print(f"📊 File contains {len(df)} rows")
        
        results = []
        conn = get_db_connection()
        if not conn:
            print("❌ Database connection failed")
            return jsonify({"error": "Database connection failed"}), 500
            
        cursor = conn.cursor()
        
        for index, row in df.iterrows():
            try:
                print(f"🔄 Processing row {index + 1}")
                
                # Convert row to dict and predict eligibility
                patient_data = row.to_dict()
                
                # Handle NaN values
                for key, value in patient_data.items():
                    if pd.isna(value):
                        patient_data[key] = 0 if key not in ['gender', 'consent'] else ''
                
                print(f"🔍 Patient data for row {index + 1}: {patient_data}")
                
                # Predict eligibility
                eligibility = predict_eligibility(trial_type, patient_data)
                print(f"🔍 Eligibility for row {index + 1}: {eligibility}")
                
                # Store in database
                table_config = execute_query(trial_type, patient_data, eligibility, 'Organization')
                if not table_config:
                    print(f"❌ Unsupported trial type for row {index + 1}")
                    results.append({
                        "row": index + 1,
                        "error": f"Unsupported trial type: {trial_type}",
                        "eligibility": "Error"
                    })
                    continue
                
                query = table_config['query']
                values = table_config['values']
                
                cursor.execute(query, values)
                patient_id = cursor.lastrowid
                
                results.append({
                    "row": index + 1,
                    "patient_id": patient_id,
                    "eligibility": eligibility,
                    "data": {k: v for k, v in patient_data.items() if not pd.isna(v)}
                })
                
                print(f"✅ Successfully processed row {index + 1}, patient_id: {patient_id}")
                
            except Exception as e:
                print(f"❌ Error processing row {index + 1}: {e}")
                results.append({
                    "row": index + 1,
                    "error": str(e),
                    "eligibility": "Error"
                })
        
        conn.commit()
        cursor.close()
        conn.close()
        
        # Summary statistics
        eligible_count = len([r for r in results if r.get('eligibility') == 'Eligible'])
        ineligible_count = len([r for r in results if r.get('eligibility') == 'Ineligible'])
        error_count = len([r for r in results if r.get('eligibility') == 'Error'])
        
        print(f"📊 Summary - Total: {len(results)}, Eligible: {eligible_count}, Ineligible: {ineligible_count}, Errors: {error_count}")
        
        return jsonify({
            "message": "File processed successfully",
            "total_processed": len(results),
            "eligible": eligible_count,
            "ineligible": ineligible_count,
            "errors": error_count,
            "results": results[:100]  # Limit results to first 100 for performance
        })
        
    except Exception as e:
        print(f"❌ Error in organization_upload: {e}")
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    """Get analytics dashboard data"""
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"error": "Database connection failed"}), 500
            
        cursor = conn.cursor(dictionary=True)
        
        # Get summary data for each trial type
        summary_data = []
        trial_tables = {
            'hypertension': 'hypertension_patients',
            'arthritis': 'arthritis_patients',
            'migraine': 'migraine_patients',
            'phase1': 'phase1_patients'
        }
        
        for trial_type, table_name in trial_tables.items():
            try:
                query = f"""
                    SELECT 
                        '{trial_type}' as trial_type,
                        COUNT(*) as total_applications,
                        SUM(CASE WHEN eligibility = 'Eligible' THEN 1 ELSE 0 END) as eligible,
                        SUM(CASE WHEN eligibility = 'Ineligible' THEN 1 ELSE 0 END) as ineligible
                    FROM {table_name}
                """
                cursor.execute(query)
                result = cursor.fetchone()
                if result:
                    summary_data.append(result)
            except mysql.connector.Error:
                # Table might not exist, skip
                continue
        
        # Get recent applications (last 30 days)
        recent_data = []
        for trial_type, table_name in trial_tables.items():
            try:
                query = f"""
                    SELECT 
                        '{trial_type}' as trial_type, 
                        COUNT(*) as count, 
                        eligibility, 
                        DATE(created_at) as date
                    FROM {table_name}
                    WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
                    GROUP BY eligibility, DATE(created_at)
                    ORDER BY date DESC
                """
                cursor.execute(query)
                results = cursor.fetchall()
                recent_data.extend(results)
            except mysql.connector.Error:
                # Table might not exist, skip
                continue
        
        cursor.close()
        conn.close()
        
        return jsonify({
            "summary": summary_data,
            "recent_trends": recent_data,
            "last_updated": datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Error in get_analytics: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/patients/<trial_type>', methods=['GET'])
def get_patients(trial_type):
    """Get all patients for a specific trial type"""
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"error": "Database connection failed"}), 500
            
        cursor = conn.cursor(dictionary=True)
        
        table_map = {
            'hypertension': 'hypertension_patients',
            'arthritis': 'arthritis_patients',
            'migraine': 'migraine_patients',
            'phase1': 'phase1_patients'
        }
        
        if trial_type not in table_map:
            return jsonify({"error": "Invalid trial type"}), 400
        
        query = f"SELECT * FROM {table_map[trial_type]} ORDER BY created_at DESC LIMIT 1000"
        cursor.execute(query)
        patients = cursor.fetchall()
        
        # Convert datetime objects to strings
        for patient in patients:
            if 'created_at' in patient and patient['created_at']:
                patient['created_at'] = patient['created_at'].isoformat()
        
        cursor.close()
        conn.close()
        
        return jsonify(patients)
        
    except Exception as e:
        print(f"Error in get_patients: {e}")
        return jsonify({"error": str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    print("🚀 Starting Virtual Patient Recruitment API...")
    
    # Load ML models on startup
    loaded_count = load_models()
    print(f"✅ Loaded {loaded_count} models: {list(MODELS.keys())}")
    
    # Test database connection
    conn = get_db_connection()
    if conn:
        print("✅ Database connection successful")
        conn.close()
    else:
        print("❌ Database connection failed")
    
    app.run(debug=True, port=5000, host='0.0.0.0')
