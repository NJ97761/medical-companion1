import firebase_admin
from firebase_admin import credentials, firestore
import os
from dotenv import load_dotenv

# Load .env file FIRST before reading any environment variables
load_dotenv()

# Now get the path - will work correctly
cred_path = os.getenv("FIREBASE_CREDENTIALS_PATH")

# Load the credentials file
cred = credentials.Certificate(cred_path)

# Initialize Firebase connection
firebase_admin.initialize_app(cred)

# Get database reference
db = firestore.client()


# -------------------------------------------------------
# STEP 2: Functions to work with the 'medications' collection
# -------------------------------------------------------

def add_medication(patient_id: str, medication_data: dict):
    """
    Save a new medication to Firestore.
    
    patient_id: who this medicine belongs to (e.g. "ramesh_01")
    medication_data: dict with name, dose, condition
    
    Firestore structure:
    medications/
        auto-generated-id/
            patient_id: "ramesh_01"
            name: "Metformin 500mg"
            dose: "500mg"
            condition: "diabetes"
    """
    # .collection() picks which collection (like a table in SQL)
    # .add() creates a new document with auto-generated ID
    doc_ref = db.collection("medications").add({
        **medication_data,        # spread all fields from the dict
        "patient_id": patient_id  # also save who this belongs to
    })
    # doc_ref is a tuple - (timestamp, document_reference)
    # doc_ref[1].id gives us the auto-generated document ID
    return doc_ref[1].id


def get_medications(patient_id: str):
    """
    Get all medications for a specific patient.
    
    Returns a list of medication dicts.
    """
    # .where() filters documents - like SQL WHERE clause
    # we only want medications belonging to this patient
    docs = db.collection("medications")\
             .where("patient_id", "==", patient_id)\
             .stream()  # .stream() executes the query and returns results
    
    medications = []
    for doc in docs:
        med = doc.to_dict()   # convert Firestore document to Python dict
        med["id"] = doc.id    # also include the document's ID
        medications.append(med)
    
    return medications


# -------------------------------------------------------
# STEP 3: Functions to work with the 'schedules' collection
# -------------------------------------------------------

def save_schedule(patient_id: str, schedule_list: list):
    """
    Save an approved medication schedule to Firestore.
    Each item in schedule_list becomes one document.
    
    schedule_list example:
    [
        {"medicine_name": "Metformin", "dose_time": "08:00", "status": "pending"},
        {"medicine_name": "Amlodipine", "dose_time": "20:00", "status": "pending"}
    ]
    """
    saved_ids = []
    for schedule_item in schedule_list:
        doc_ref = db.collection("schedules").add({
            **schedule_item,
            "patient_id": patient_id,
            "status": "pending"  # always starts as pending
        })
        saved_ids.append(doc_ref[1].id)
    
    return saved_ids


def get_schedules(patient_id: str):
    """
    Get all schedules for a specific patient.
    """
    docs = db.collection("schedules")\
             .where("patient_id", "==", patient_id)\
             .stream()
    
    schedules = []
    for doc in docs:
        schedule = doc.to_dict()
        schedule["id"] = doc.id
        schedules.append(schedule)
    
    return schedules


def get_pending_schedules():
    """
    Get ALL pending schedules across ALL patients.
    Used by APScheduler to check for missed doses.
    """
    docs = db.collection("schedules")\
             .where("status", "==", "pending")\
             .stream()
    
    schedules = []
    for doc in docs:
        schedule = doc.to_dict()
        schedule["id"] = doc.id
        schedules.append(schedule)
    
    return schedules


def mark_schedule_missed(schedule_id: str):
    """
    Update a schedule's status from 'pending' to 'missed'.
    Called by APScheduler when a dose is overdue.
    """
    # .document(id) finds a specific document by its ID
    # .update() changes only the fields you specify
    db.collection("schedules")\
      .document(schedule_id)\
      .update({"status": "missed"})


def save_alert(alert_data: dict):
    """
    Save a missed dose alert to Firestore.
    The caregiver screen listens to this collection in real time.
    """
    db.collection("alerts").add(alert_data)