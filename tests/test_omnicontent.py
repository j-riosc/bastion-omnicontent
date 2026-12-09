from fastapi.testclient import TestClient
import pytest

from app import main as app_main
from app.config import Settings, get_settings
from app.schemas import ContentPiece, ContentRequest, ContentResponse


def _build_test_settings() -> Settings:
    """Crea una configuracion aislada para pruebas sin depender de secretos reales."""
    return Settings(
        gemini_api_key="test-gemini-key-123456",
        gemini_model="gemini-3.5-flash-lite",
        bastion_api_key="test-bastion-secret-key-987654",
        app_env="development",
    )


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    """Provee un TestClient con configuracion controlada y override de get_settings."""
    test_settings = _build_test_settings()
    monkeypatch.setattr("app.security.get_settings", lambda: test_settings)
    app_main.app.dependency_overrides[get_settings] = lambda: test_settings
    test_client = TestClient(app_main.app)
    yield test_client
    app_main.app.dependency_overrides.clear()


def test_health_endpoint_returns_ok(client: TestClient) -> None:
    """Verifica que /health responde HTTP 200 y el estado esperado."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "bastion-omnicontent"}


def test_generate_rejects_missing_api_key(client: TestClient) -> None:
    """Verifica que una peticion sin X-Bastion-Key sea rechazada con HTTP 401."""
    payload = {
        "nombre_pyme": "Clinica Dental Bella Vista",
        "rubro": "Odontologia",
        "oferta_principal": "Limpieza y evaluacion preventiva",
        "publico_objetivo": "Profesionales en Ciudad de Panama",
    }
    response = client.post("/api/v1/content/generate", json=payload)
    assert response.status_code == 401


def test_generate_rejects_invalid_channel_with_422(client: TestClient) -> None:
    """Verifica que un canal fuera del catalogo permitido retorne HTTP 422."""
    payload = {
        "nombre_pyme": "Clinica Dental Bella Vista",
        "rubro": "Odontologia",
        "oferta_principal": "Limpieza y evaluacion preventiva",
        "publico_objetivo": "Profesionales en Ciudad de Panama",
        "canal": "tiktok_live",
    }
    response = client.post(
        "/api/v1/content/generate",
        headers={"X-Bastion-Key": "test-bastion-secret-key-987654"},
        json=payload,
    )
    assert response.status_code == 422


def test_generate_success_with_valid_key_and_mocked_generator(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verifica el flujo completo HTTP 200 validando el contrato ContentResponse."""
    def _fake_generate(request: ContentRequest) -> ContentResponse:
        return ContentResponse(
            pyme=request.nombre_pyme,
            canal=request.canal,
            enfoque_local="Contenido para Odontologia en Panama",
            pieza=ContentPiece(
                gancho="Agenda tu revision dental sin perder tu jornada",
                cuerpo="Atencion odontologica programada para profesionales en Ciudad de Panama.",
                cta_botops="Escribenos por WhatsApp y coordina tu turno con BASTION BotOps.",
                hashtags=["Panama", "Odontologia", "BastionBotOps"],
            ),
        )

    monkeypatch.setattr(app_main, "generate_content_piece", _fake_generate)

    payload = {
        "nombre_pyme": "Clinica Dental Bella Vista",
        "rubro": "Odontologia",
        "oferta_principal": "Limpieza y evaluacion preventiva",
        "publico_objetivo": "Profesionales en Ciudad de Panama",
        "canal": "whatsapp",
        "tono": "consultivo",
    }
    response = client.post(
        "/api/v1/content/generate",
        headers={"X-Bastion-Key": "test-bastion-secret-key-987654"},
        json=payload,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["pyme"] == "Clinica Dental Bella Vista"
    assert body["canal"] == "whatsapp"
    assert "gancho" in body["pieza"]
    assert "cta_botops" in body["pieza"]


def test_generate_returns_502_when_generator_raises_value_error(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verifica que un fallo de respuesta invalida del generador devuelva HTTP 502."""
    def _failing_generate(_request: ContentRequest) -> ContentResponse:
        raise ValueError("JSON vacio o invalido")

    monkeypatch.setattr(app_main, "generate_content_piece", _failing_generate)

    payload = {
        "nombre_pyme": "Clinica Dental Bella Vista",
        "rubro": "Odontologia",
        "oferta_principal": "Limpieza y evaluacion preventiva",
        "publico_objetivo": "Profesionales en Ciudad de Panama",
    }
    response = client.post(
        "/api/v1/content/generate",
        headers={"X-Bastion-Key": "test-bastion-secret-key-987654"},
        json=payload,
    )
    assert response.status_code == 502
