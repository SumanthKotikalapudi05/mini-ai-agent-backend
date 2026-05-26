import httpx
from fastapi import APIRouter, HTTPException
from app.core.config import settings
from app.schemas.chat import ModelInfo, ModelsResponse

router = APIRouter()


@router.get("", response_model=ModelsResponse)
async def list_models():
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
            r.raise_for_status()
            data = r.json()
    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to Ollama. Run: ollama serve"
        )

    models = []
    for m in data.get("models", []):
        name = m.get("name", "")
        size_bytes = m.get("size", 0)
        size_str = f"{size_bytes / 1e9:.1f}GB" if size_bytes else None
        models.append(ModelInfo(
            id=name,
            name=name.split(":")[0].title(),
            provider="ollama",
            size=size_str,
            is_available=True,
        ))

    return ModelsResponse(models=models, default_model=settings.OLLAMA_DEFAULT_MODEL)