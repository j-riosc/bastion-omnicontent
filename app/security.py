import hmac
from fastapi import Header, HTTPException, status
from app.config import get_settings


def verify_bastion_key(
    x_bastion_key: str | None = Header(default=None, alias="X-Bastion-Key"),
) -> str:
    """Valida la cabecera X-Bastion-Key contra la clave configurada."""
    settings = get_settings()
    if not x_bastion_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Falta la cabecera X-Bastion-Key",
        )

    is_valid = hmac.compare_digest(
        x_bastion_key.encode("utf-8"),
        settings.bastion_api_key.encode("utf-8"),
    )
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Clave X-Bastion-Key invalida",
        )

    return x_bastion_key
