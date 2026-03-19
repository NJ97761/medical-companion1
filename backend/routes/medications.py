from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.firebase_service import add_medication, get_medications

# -------------------------------------------------------
# WHAT IS A ROUTER?
# Instead of putting all routes in main.py, we split them
# into separate files. This router handles everything
# related to /medications endpoints.
# We'll register it in main.py later.
# -------------------------------------------------------
router = APIRouter(
    prefix="/api/medications",  # all routes here start with /api/medications
    tags=["Medications"]        # groups them together in /docs page
)


# -------------------------------------------------------
# WHAT IS A PYDANTIC MODEL?
# It defines the shape of the data we expect to receive.
# FastAPI automatically validates incoming JSON against this.
# If the frontend sends wrong data, FastAPI rejects it with
# a clear error message before it even reaches your code.
# -------------------------------------------------------
class MedicationInput(BaseModel):
    patient_id: str       # who this medicine belongs to
    name: str             # e.g. "Metformin 500mg"
    dose: str             # e.g. "500mg"
    condition: str        # e.g. "diabetes"
    stock_days: int = 30  # how many days of stock, default 30


# -------------------------------------------------------
# ROUTE 1: POST /api/medications
# Frontend calls this when user adds a new medicine.
# -------------------------------------------------------
@router.post("/")
def create_medication(medication: MedicationInput):
    """
    Save a new medication to Firestore.
    
    Example request body:
    {
        "patient_id": "ramesh_01",
        "name": "Metformin 500mg",
        "dose": "500mg",
        "condition": "diabetes",
        "stock_days": 30
    }
    """
    try:
        # Convert pydantic model to dict and save to Firestore
        medication_data = {
            "name": medication.name,
            "dose": medication.dose,
            "condition": medication.condition,
            "stock_days": medication.stock_days
        }
        
        # Call our firebase service to save it
        doc_id = add_medication(medication.patient_id, medication_data)
        
        # Return success response
        return {
            "status": "success",
            "message": "Medication saved successfully",
            "id": doc_id
        }
    
    except Exception as e:
        # If anything goes wrong, return a proper error
        # HTTPException tells FastAPI to return an HTTP error response
        # 500 = Internal Server Error
        raise HTTPException(status_code=500, detail=str(e))


# -------------------------------------------------------
# ROUTE 2: GET /api/medications/{patient_id}
# Frontend calls this to load all medicines for a patient.
# {patient_id} is a URL parameter - it changes per request.
# e.g. /api/medications/ramesh_01
# -------------------------------------------------------
@router.get("/{patient_id}")
def fetch_medications(patient_id: str):
    """
    Get all medications for a specific patient.
    
    Example: GET /api/medications/ramesh_01
    
    Returns:
    {
        "patient_id": "ramesh_01",
        "medications": [
            {"id": "abc123", "name": "Metformin 500mg", ...},
            {"id": "def456", "name": "Amlodipine 5mg", ...}
        ],
        "count": 2
    }
    """
    try:
        medications = get_medications(patient_id)
        return {
            "patient_id": patient_id,
            "medications": medications,
            "count": len(medications)  # how many medicines this patient has
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))