from fastapi import APIRouter

from app.config import get_settings
from app.schemas.common import HealthRead

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthRead, status_code=200, summary="Проверка работоспособности")
def health() -> HealthRead:
    """Возвращает `ok`, если сервис запущен. Используется оркестратором и мониторингом."""
    return HealthRead(status="ok", version=get_settings().version)
