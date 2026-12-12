"""CORS: явный список источников из настроек. Токен передаётся заголовком Authorization, а не cookie,
поэтому allow_credentials=False: связка «список источников + credentials» не нужна и опасна."""

from starlette.applications import Starlette
from starlette.middleware.cors import CORSMiddleware


def configure_cors(app: Starlette, origins: list[str]) -> None:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
        max_age=600,
    )
