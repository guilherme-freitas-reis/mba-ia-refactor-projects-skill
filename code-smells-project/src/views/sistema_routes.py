import logging

from flask import Blueprint, jsonify, request

from src.config.settings import VERSAO
from src.models.erros import BancoIndisponivel

logger = logging.getLogger(__name__)


def criar_rotas_de_sistema(controller, exigir_admin, ambiente):
    rotas = Blueprint("sistema", __name__)

    @rotas.get("/")
    def index():
        return jsonify({
            "mensagem": "Bem-vindo à API da Loja",
            "versao": VERSAO,
            "endpoints": {
                "produtos": "/produtos",
                "usuarios": "/usuarios",
                "pedidos": "/pedidos",
                "login": "/login",
                "relatorios": "/relatorios/vendas",
                "health": "/health",
            },
        })

    @rotas.get("/health")
    def health_check():
        try:
            contagens = controller.contar_registros()
        except BancoIndisponivel as erro:
            logger.exception("Falha no health check")
            return jsonify({"status": "erro", "detalhes": erro.mensagem}), 500
        return jsonify({
            "status": "ok",
            "database": "connected",
            "counts": contagens,
            "versao": VERSAO,
            "ambiente": ambiente,
        })

    @rotas.post("/admin/reset-db")
    @exigir_admin
    def reset_database():
        controller.resetar_banco()
        return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True})

    @rotas.post("/admin/query")
    @exigir_admin
    def executar_query():
        return jsonify({"dados": controller.consultar(request.get_json()), "sucesso": True})

    return rotas
