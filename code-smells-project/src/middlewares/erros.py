import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from src.models.erros import (
    AcessoNegado,
    CredenciaisInvalidas,
    ErroDeDominio,
    ErroDeValidacao,
    NaoEncontrado,
    PedidoRecusado,
)

logger = logging.getLogger(__name__)

STATUS_POR_ERRO = {
    ErroDeValidacao: 400,
    PedidoRecusado: 400,
    CredenciaisInvalidas: 401,
    AcessoNegado: 403,
    NaoEncontrado: 404,
}


def registrar_tratamento_de_erros(app):
    @app.errorhandler(ErroDeDominio)
    def erro_de_dominio(erro):
        return jsonify({"erro": erro.mensagem, **erro.campos}), STATUS_POR_ERRO[type(erro)]

    @app.errorhandler(Exception)
    def erro_inesperado(erro):
        if isinstance(erro, HTTPException):
            return erro
        logger.exception("Erro inesperado")
        return jsonify({"erro": "Erro interno do servidor"}), 500
