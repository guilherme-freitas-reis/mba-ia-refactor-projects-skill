import logging

from src.controllers.validacao import exigir_objeto, exigir_texto
from src.models.erros import ErroDeValidacao

logger = logging.getLogger(__name__)


class SistemaController:
    def __init__(self, sistema):
        self._sistema = sistema

    def contar_registros(self):
        return self._sistema.contar_registros()

    def resetar_banco(self):
        self._sistema.resetar()
        logger.warning("Banco de dados resetado")

    def consultar(self, dados):
        consulta = exigir_objeto(dados).get("sql", "")
        if not consulta:
            raise ErroDeValidacao("Query não informada")
        if not exigir_texto(consulta, "Consulta inválida").strip().upper().startswith("SELECT"):
            raise ErroDeValidacao("Apenas consultas SELECT são permitidas")
        return self._sistema.consultar(consulta)
