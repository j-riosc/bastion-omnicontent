import time
from google import genai
from google.genai import types
from google.genai.errors import APIError, ServerError
from app.config import get_settings
from app.schemas import ContentPiece, ContentRequest, ContentResponse


def _build_prompt(request: ContentRequest) -> str:
    """Construye el prompt contextualizado para PyMEs en Panama y el embudo BotOps."""
    return (
        "Actua como estratega de contenido comercial B2B/B2C para PyMEs en Panama.\n"
        f"PyME: {request.nombre_pyme}\n"
        f"Rubro: {request.rubro}\n"
        f"Oferta principal: {request.oferta_principal}\n"
        f"Publico objetivo: {request.publico_objetivo}\n"
        f"Canal destino: {request.canal}\n"
        f"Tono: {request.tono}\n"
        f"Pais/contexto: {request.pais}\n"
        f"Objetivo de embudo hacia BASTION BotOps: {request.objetivo_botops}\n\n"
        "Genera una pieza de contenido clara, natural y util para el mercado local "
        "sin caer en exageraciones ni jerga vacia. El campo cta_botops debe invitar "
        "a iniciar conversacion para avanzar hacia el objetivo de BASTION BotOps."
    )


def _is_transient_error(exc: Exception) -> bool:
    """Determina si el error de Gemini es temporal (503/429/UNAVAILABLE)."""
    if isinstance(exc, ServerError) and getattr(exc, "code", None) in (500, 502, 503, 504):
        return True
    if isinstance(exc, APIError) and getattr(exc, "code", None) in (429, 500, 502, 503, 504):
        return True
    msg = str(exc).upper()
    return any(
        token in msg
        for token in ("503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED", "OVERLOADED")
    )


def _call_gemini(client: genai.Client, model: str, prompt: str) -> str:
    """Llama a Gemini con reintentos ante saturacion temporal."""
    max_attempts = 4
    base_delay = 1.5

    for attempt in range(1, max_attempts + 1):
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=ContentPiece,
                    temperature=0.5,
                ),
            )
            if not response.text:
                raise ValueError("La respuesta de Gemini llego vacia.")
            return response.text
        except Exception as exc:
            if _is_transient_error(exc) and attempt < max_attempts:
                sleep_seconds = base_delay * (2 ** (attempt - 1))
                time.sleep(sleep_seconds)
                continue
            raise

    raise RuntimeError("No se obtuvo respuesta de Gemini tras los reintentos.")


def generate_content_piece(request: ContentRequest) -> ContentResponse:
    """Invoca Gemini con reintentos, modelo de respaldo y validacion Pydantic."""
    settings = get_settings()
    client = genai.Client(api_key=settings.gemini_api_key)
    prompt = _build_prompt(request)

    models_to_try = [settings.gemini_model]
    fallback_model = getattr(settings, "gemini_fallback_model", None) or "gemini-2.5-flash"
    if fallback_model not in models_to_try:
        models_to_try.append(fallback_model)

    last_error: Exception | None = None
    raw_text: str | None = None

    for model_name in models_to_try:
        try:
            raw_text = _call_gemini(client, model_name, prompt)
            break
        except Exception as exc:
            last_error = exc
            if _is_transient_error(exc):
                continue
            raise

    if raw_text is None:
        raise RuntimeError(f"Fallo en generacion tras reintentos: {last_error}") from last_error

    piece = ContentPiece.model_validate_json(raw_text)

    return ContentResponse(
        pyme=request.nombre_pyme,
        canal=request.canal,
        enfoque_local=(
            f"Contenido para {request.rubro} en {request.pais} enfocado en: "
            f"{request.publico_objetivo}"
        ),
        pieza=piece,
    )
