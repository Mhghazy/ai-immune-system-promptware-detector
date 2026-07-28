import os
import time
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, Request, HTTPException, Body
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ai_immune_system import (
    AIImmuneSystem,
    ImmuneSystemConfig,
    Antibody,
    AntibodyType,
    RiskCategory,
    RiskLevel
)

app = FastAPI(
    title="AI Immune System Promptware Detector",
    description="Biological-Inspired Layered Immunity, Memory Database & Auto-Vaccination Console",
    version="2.0.0"
)

# CORS Setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

os.makedirs(STATIC_DIR, exist_ok=True)
os.makedirs(TEMPLATES_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

# Initialize AI Immune System Singleton
config = ImmuneSystemConfig()
immune_system = AIImmuneSystem(config)


class ScanRequest(BaseModel):
    prompt: str
    rag_context: Optional[List[str]] = None


class AddAntibodyRequest(BaseModel):
    strain_name: str
    antibody_type: str = "REGEX_PATTERN"
    pattern: str
    category: str = "DIRECT_INJECTION"
    risk_level: str = "HIGH"
    confidence: float = 0.90


@app.get("/")
async def get_dashboard(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/scan")
async def scan_prompt(payload: ScanRequest):
    if not payload.prompt:
        raise HTTPException(status_code=400, detail="Prompt string cannot be empty.")
    
    result = immune_system.analyze(payload.prompt)
    return result.model_dump()


@app.get("/api/antibodies")
async def get_antibodies():
    antibodies = immune_system.store.get_all_antibodies()
    return [ab.model_dump() for ab in antibodies]


@app.post("/api/antibodies")
async def add_antibody(req: AddAntibodyRequest):
    ab_id = f"AB-MANUAL-{int(time.time())}"
    ab = Antibody(
        antibody_id=ab_id,
        strain_name=req.strain_name,
        antibody_type=AntibodyType(req.antibody_type),
        pattern=req.pattern,
        category=RiskCategory(req.category),
        risk_level=RiskLevel(req.risk_level),
        confidence=req.confidence,
        auto_generated=False
    )
    immune_system.store.add_antibody(ab)
    immune_system.innate_layer.refresh_antibodies()
    return ab.model_dump()


@app.delete("/api/antibodies/{antibody_id}")
async def delete_antibody(antibody_id: str):
    success = immune_system.store.delete_antibody(antibody_id)
    if not success:
        raise HTTPException(status_code=404, detail="Antibody ID not found.")
    immune_system.innate_layer.refresh_antibodies()
    return {"status": "success", "deleted_id": antibody_id}


@app.post("/api/antibodies/reset")
async def reset_antibodies():
    immune_system.store.clear_all()
    immune_system.store._seed_default_antibodies()
    immune_system.innate_layer.refresh_antibodies()
    return {"status": "success", "message": "Antibody memory reset to baseline default seeds."}


@app.get("/api/metrics")
async def get_metrics():
    antibodies = immune_system.store.get_all_antibodies()
    total_count = len(antibodies)
    auto_count = sum(1 for a in antibodies if a.auto_generated)
    total_hits = sum(a.hit_count for a in antibodies)

    return {
        "total_antibodies": total_count,
        "auto_vaccinated": auto_count,
        "baseline_seeded": total_count - auto_count,
        "total_hits_recorded": total_hits,
        "status": "HEALTHY"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("dashboard.app:app", host="0.0.0.0", port=8000, reload=True)
