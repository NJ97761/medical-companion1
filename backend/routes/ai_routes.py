from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.claude_service import generate_medication_schedule
from services.firebase_service import save_schedule

# -------------------------------------------------------
# Router for all /api/ai endpoints
# -------------------------------------------------------
router = APIRouter(
    prefix="/api/ai",
    tags=["AI"]
)


# -------------------------------------------------------
# Input shape we expect from the frontend
# -------------------------------------------------------
class ScheduleRequest(BaseModel):
    patient_id: str
    medicines: list      # ["Metformin 500mg", "Amlodipine 5mg"]
    conditions: list     # ["Diabetes", "Hypertension"]


class ApproveRequest(BaseModel):
    patient_id: str
    schedule: list       # the schedule array from AI suggestion


# -------------------------------------------------------
# ROUTE 1: POST /api/ai/schedule
# Frontend sends medicines + conditions
# We call Claude and return the AI suggestion
# Status is "pending_approval" — not saved yet!
# Patient must approve before saving to Firestore
# -------------------------------------------------------
@router.post("/schedule")
def get_ai_schedule(request: ScheduleRequest):
    """
    Generate AI medication schedule using Claude.
    
    Example request:
    {
        "patient_id": "ramesh_01",
        "medicines": ["Metformin 500mg", "Amlodipine 5mg"],
        "conditions": ["Diabetes", "Hypertension"]
    }
    """
    try:
        # Call Claude AI to generate the schedule
        ai_suggestion = generate_medication_schedule(
            medicines=request.medicines,
            conditions=request.conditions
        )
        
        # Return as pending_approval — frontend shows
        # approve/edit/reject buttons at this point
        return {
            "status": "pending_approval",
            "patient_id": request.patient_id,
            "ai_suggestion": ai_suggestion
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -------------------------------------------------------
# ROUTE 2: POST /api/ai/approve
# Called when patient taps "Approve & Save" button
# Saves the approved schedule to Firestore
# -------------------------------------------------------
@router.post("/approve")
def approve_schedule(request: ApproveRequest):
    """
    Save approved schedule to Firestore.
    
    Example request:
    {
        "patient_id": "ramesh_01",
        "schedule": [
            {"medicine": "Metformin 500mg", "time": "8:00 AM", "instruction": "..."}
        ]
    }
    """
    try:
        # Save each schedule item to Firestore
        saved_ids = save_schedule(request.patient_id, request.schedule)
        
        return {
            "status": "approved",
            "saved": True,
            "schedule_ids": saved_ids,
            "message": "Schedule approved and saved successfully"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))