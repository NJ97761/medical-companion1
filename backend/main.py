from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from routes.medications import router as medications_router
from routes.ai_routes import router as ai_router

load_dotenv()

app = FastAPI(
    title="Medicine Companion API",
    description="Backend for elderly medication management",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all routers
app.include_router(medications_router)
app.include_router(ai_router)

@app.get("/")
def root():
    return {"status": "Medicine Companion API is running ✅"}