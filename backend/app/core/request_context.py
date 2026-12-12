"""request_id текущего запроса. Хранится в ContextVar: доступен обработчикам ошибок и записям лога без передачи параметров."""

import re
import uuid
from contextvars import ContextVar

REQUEST_ID_HEADER = "X-Request-ID"
_request_id: ContextVar[str] = ContextVar("request_id", default="-")
_SAFE = re.compile(r"^[A-Za-z0-9._-]{8,64}$")


def new_request_id(incoming: str | None = None) -> str:
    """Присланный клиентом/прокси id берём, только если он безопасен для лога (нет переводов строк и пр.); иначе генерируем."""
    return incoming if incoming and _SAFE.match(incoming) else uuid.uuid4().hex


def set_request_id(value: str) -> None:
    _request_id.set(value)


def get_request_id() -> str:
    return _request_id.get()
