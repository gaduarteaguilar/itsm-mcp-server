# REST API for the ITSM Incident Priority & SLA Checker.
# It reuses the same rules as the MCP server, imported from itsm_core.py.

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from itsm_core import calculate_priority, check_sla


class PriorityResponse(BaseModel):
    impact: str = Field(description="Business impact: High, Medium or Low")
    urgency: str = Field(description="How quickly it needs fixing: High, Medium or Low")
    priority: str = Field(description="Calculated incident priority, P1 to P4")


class SlaResponse(BaseModel):
    priority: str = Field(description="Incident priority, P1 to P4")
    resolution_target: int = Field(description="Resolution target in minutes")
    percentage_used: float = Field(description="Percentage of the resolution target used")
    status: str = Field(description="Within SLA, At risk or Breached")


app = FastAPI(title="ITSM Incident Priority and SLA API", version="1.0.0")


@app.get("/")
def root():
    """Describe the service and link to its documentation."""
    return {"message": "ITSM Incident Priority and SLA API", "docs": "/docs"}


@app.get("/priority", response_model=PriorityResponse)
def get_priority(impact: str, urgency: str):
    """Calculate the incident priority from impact and urgency."""
    try:
        return calculate_priority(impact, urgency)
    except ValueError as error:
        # Turn a business-rule error into a clear 400 Bad Request.
        raise HTTPException(status_code=400, detail=str(error))


@app.get("/sla-check", response_model=SlaResponse)
def get_sla_check(priority: str, minutes_open: int):
    """Check how much of the resolution target an incident has used."""
    try:
        return check_sla(priority, minutes_open)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))