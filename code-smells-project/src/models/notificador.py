import logging

from src.models.pedido_model import STATUS_APROVADO, STATUS_CANCELADO

logger = logging.getLogger(__name__)

AVISOS_POR_STATUS = {
    STATUS_APROVADO: "Notificação simulada: pedido %s aprovado, preparar envio",
    STATUS_CANCELADO: "Notificação simulada: pedido %s cancelado, devolver estoque manualmente",
}


class Notificador:
    def pedido_criado(self, pedido_id):
        logger.info("Notificação simulada: pedido %s recebido", pedido_id)

    def status_alterado(self, pedido_id, status):
        aviso = AVISOS_POR_STATUS.get(status)
        if aviso:
            logger.info(aviso, pedido_id)
