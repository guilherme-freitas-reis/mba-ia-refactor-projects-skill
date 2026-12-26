import hmac
from functools import wraps

from flask import request

from src.models.erros import AcessoNegado


def criar_exigencia_de_admin(token_esperado):
    def exigir_admin(handler):
        @wraps(handler)
        def protegido(*args, **kwargs):
            recebido = request.headers.get("X-Admin-Token", "")
            if not token_esperado or not hmac.compare_digest(recebido.encode(), token_esperado.encode()):
                raise AcessoNegado("Acesso negado")
            return handler(*args, **kwargs)

        return protegido

    return exigir_admin
