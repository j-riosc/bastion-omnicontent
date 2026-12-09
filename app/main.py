from fastapi import Depends, FastAPI, HTTPException, status
from app.generator import generate_content_piece
from app.schemas import ContentRequest, ContentResponse
from app.security import verify_bastion_key

app = FastAPI(
    title="BASTION OmniContent API",
    version="0.1.0",
    description="Generador omnicanal estructurado para PyMEs y embudo BASTION BotOps.",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Verifica que el servicio HTTP esta operativo sin consumir cuota de IA."""
    return {"status": "ok", "service": "bastion-omnicontent"}


@app.post(
    "/api/v1/content/generate",
    response_model=ContentResponse,
    status_code=status.HTTP_200_OK,
)
def create_content(
    payload: ContentRequest,
    _: str = Depends(verify_bastion_key),
) -> ContentResponse:
    """Genera una pieza de contenido validada previa autenticacion X-Bastion-Key."""
    try:
        return generate_content_piece(payload)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Respuesta invalida del motor de generacion: {exc}",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Error al comunicarse con el servicio de generacion.",
        ) from exc
