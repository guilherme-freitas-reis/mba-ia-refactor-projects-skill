import os
from dataclasses import dataclass, field

VERSAO = "1.0.0"


@dataclass(frozen=True)
class Config:
    database_path: str = "loja.db"
    host: str = "0.0.0.0"
    port: int = 5000
    debug: bool = False
    ambiente: str = "producao"
    cors_origins: tuple = ("*",)
    admin_token: str = field(default="", repr=False)


def carregar_config(env=os.environ):
    origens = env.get("CORS_ORIGINS", "*").split(",")
    return Config(
        database_path=env.get("DATABASE_PATH") or "loja.db",
        host=env.get("HOST") or "0.0.0.0",
        port=int(env.get("PORT") or 5000),
        debug=env.get("DEBUG", "false").lower() == "true",
        ambiente=env.get("AMBIENTE") or "producao",
        cors_origins=tuple(origem.strip() for origem in origens if origem.strip()),
        admin_token=env.get("ADMIN_TOKEN", ""),
    )
