from src.controllers.validacao import (
    exigir_id,
    exigir_numero,
    exigir_objeto,
    exigir_objeto_preenchido,
)
from src.models.erros import ErroDeValidacao, NaoEncontrado
from src.models.pedido_model import STATUS_VALIDOS

ITEM_INVALIDO = "Item inválido: informe produto_id e quantidade"


def validar_item(item):
    if not isinstance(item, dict):
        raise ErroDeValidacao(ITEM_INVALIDO)
    produto_id = exigir_id(item.get("produto_id"), ITEM_INVALIDO)
    quantidade = exigir_numero(item.get("quantidade"), ITEM_INVALIDO)
    if quantidade <= 0:
        raise ErroDeValidacao("Quantidade deve ser maior que zero")
    return {"produto_id": produto_id, "quantidade": quantidade}


def validar_pedido(dados):
    exigir_objeto_preenchido(dados)
    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])
    if not usuario_id:
        raise ErroDeValidacao("Usuario ID é obrigatório")
    if not itens:
        raise ErroDeValidacao("Pedido deve ter pelo menos 1 item")
    if not isinstance(itens, list):
        raise ErroDeValidacao("Itens inválidos")
    return exigir_id(usuario_id, "Usuario ID inválido"), [validar_item(item) for item in itens]


class PedidoController:
    def __init__(self, pedidos, notificador):
        self._pedidos = pedidos
        self._notificador = notificador

    def criar(self, dados):
        usuario_id, itens = validar_pedido(dados)
        pedido = self._pedidos.criar(usuario_id, itens)
        self._notificador.pedido_criado(pedido["pedido_id"])
        return pedido

    def listar(self):
        return self._pedidos.listar()

    def listar_por_usuario(self, usuario_id):
        return self._pedidos.listar_por_usuario(usuario_id)

    def atualizar_status(self, pedido_id, dados):
        status = exigir_objeto(dados).get("status", "")
        if status not in STATUS_VALIDOS:
            raise ErroDeValidacao("Status inválido")
        if not self._pedidos.atualizar_status(pedido_id, status):
            raise NaoEncontrado("Pedido não encontrado")
        self._notificador.status_alterado(pedido_id, status)

    def relatorio_de_vendas(self):
        return self._pedidos.relatorio_de_vendas()
