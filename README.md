# BASTION OmniContent

Microservicio FastAPI para generar piezas de contenido estructuradas por canal (`whatsapp`, `linkedin`, `instagram`, `facebook`, `short_video`) orientadas a PyMEs en Panama y al embudo de BASTION BotOps.

## Variables de entorno

- `APP_ENV`: entorno de ejecucion (`production`).
- `GEMINI_API_KEY`: clave de API para `google-genai`.
- `GEMINI_MODEL`: modelo principal configurado (ej. `gemini-2.5-flash`).
- `BASTION_API_KEY`: clave requerida en la cabecera `X-Bastion-Key` para endpoints protegidos.

## Endpoints

- `GET /health`: verificacion de estado del servicio.
- `POST /api/v1/content/generate`: genera y valida (`ContentResponse`) una pieza segun `canal`, `tono`, `rubro`, `oferta_principal`, `publico_objetivo` y `pais`.

## Verificacion local

- `flake8`
- `pip-audit`
- `pytest -v`
