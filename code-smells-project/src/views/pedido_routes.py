from flask import Blueprint, jsonify, request


def criar_rotas_de_pedido(controller):
    rotas = Blueprint("pedidos", __name__)

    @rotas.post("/pedidos")
    def criar_pedido():
        pedido = controller.criar(request.get_json(silent=True))
        return jsonify({"dados": pedido, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201

    @rotas.get("/pedidos")
    def listar_todos_pedidos():
        return jsonify({"dados": controller.listar(), "sucesso": True})

    @rotas.get("/pedidos/usuario/<id:usuario_id>")
    def listar_pedidos_usuario(usuario_id):
        return jsonify({"dados": controller.listar_por_usuario(usuario_id), "sucesso": True})

    @rotas.put("/pedidos/<id:pedido_id>/status")
    def atualizar_status_pedido(pedido_id):
        controller.atualizar_status(pedido_id, request.get_json(silent=True))
        return jsonify({"sucesso": True, "mensagem": "Status atualizado"})

    @rotas.get("/relatorios/vendas")
    def relatorio_vendas():
        return jsonify({"dados": controller.relatorio_de_vendas(), "sucesso": True})

    return rotas
