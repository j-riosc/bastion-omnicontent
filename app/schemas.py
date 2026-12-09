from typing import Literal
from pydantic import BaseModel, Field


CanalTipo = Literal["whatsapp", "instagram", "linkedin", "facebook", "short_video"]
TonoTipo = Literal["profesional", "cercano", "directo", "consultivo"]


class ContentRequest(BaseModel):
    """Contrato de entrada validado para generar piezas de contenido."""

    nombre_pyme: str = Field(..., min_length=2, max_length=120)
    rubro: str = Field(..., min_length=2, max_length=120)
    oferta_principal: str = Field(..., min_length=5, max_length=500)
    publico_objetivo: str = Field(..., min_length=3, max_length=200)
    canal: CanalTipo = Field(default="whatsapp")
    tono: TonoTipo = Field(default="consultivo")
    pais: str = Field(default="Panama", min_length=2, max_length=60)
    objetivo_botops: str = Field(
        default="Agendar diagnostico o cotizacion via BASTION BotOps",
        min_length=5,
        max_length=240,
    )


class ContentPiece(BaseModel):
    """Pieza individual estructurada lista para usar o automatizar."""

    gancho: str = Field(..., min_length=3, max_length=220)
    cuerpo: str = Field(..., min_length=10, max_length=2000)
    cta_botops: str = Field(..., min_length=5, max_length=300)
    hashtags: list[str] = Field(default_factory=list, max_length=10)


class ContentResponse(BaseModel):
    """Contrato de salida estrictamente validado antes de responder."""

    pyme: str
    canal: CanalTipo
    enfoque_local: str = Field(..., min_length=5, max_length=300)
    pieza: ContentPiece
