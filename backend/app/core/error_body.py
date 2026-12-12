"""Единый формат ошибки API: {code, message, details, request_id}. Не зависит от FastAPI — проверяется обычными тестами."""

from typing import Any

CODES: dict[int, str] = {
    400: "bad_request",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    405: "method_not_allowed",
    409: "conflict",
    422: "validation_error",
    429: "too_many_requests",
}
INTERNAL = "internal_error"


def code_for(status: int) -> str:
    return CODES.get(status, INTERNAL if status >= 500 else "http_error")


def error_body(status: int, message: str, request_id: str, details: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """details — всегда список (пустой, если нечего уточнять): клиенту не нужно проверять тип."""
    return {"code": code_for(status), "message": message, "details": details or [], "request_id": request_id}


def validation_details(errors: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Из ошибок Pydantic оставляем только loc/msg/type: input и ctx могут содержать присланные данные (например, пароль)."""
    return [{"loc": list(e.get("loc", ())), "msg": str(e.get("msg", "")), "type": str(e.get("type", ""))} for e in errors]
