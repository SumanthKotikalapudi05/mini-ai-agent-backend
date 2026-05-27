"""
app/api/routes/personas.py
Routes for personas and prompt templates.
"""

from fastapi import APIRouter
from app.data.personas import PERSONAS
from app.data.templates import TEMPLATES
from app.schemas.chat import PersonasResponse, TemplatesResponse, PersonaMode, PromptTemplate

router = APIRouter()


@router.get("/personas", response_model=PersonasResponse)
async def list_personas():
    """Return all available persona modes."""
    return PersonasResponse(
        personas=[PersonaMode(**p) for p in PERSONAS]
    )


@router.get("/templates", response_model=TemplatesResponse)
async def list_templates():
    """Return all prompt templates."""
    return TemplatesResponse(
        templates=[PromptTemplate(**t) for t in TEMPLATES]
    )