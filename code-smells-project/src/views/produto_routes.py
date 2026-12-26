from flask import Blueprint, jsonify, request

CAMPOS_PUBLICOS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")


def serializar_produto(produto):
    return {campo: produto[campo] for campo in CAMPOS_PUBLICOS}


def criar_rotas_de_produto(controller):
    rotas = Blueprint("produtos", __name__)

    @rotas.get("/produtos")
    def listar_produtos():
        produtos = [serializar_produto(produto) for produto in controller.listar()]
        return jsonify({"dados": produtos, "sucesso": True})

    @rotas.get("/produtos/busca")
    def buscar_produtos():
        encontrados = controller.pesquisar(
            request.args.get("q", ""),
            request.args.get("categoria"),
            request.args.get("preco_min"),
            request.args.get("preco_max"),
        )
        produtos = [serializar_produto(produto) for produto in encontrados]
        return jsonify({"dados": produtos, "total": len(produtos), "sucesso": True})

    @rotas.get("/produtos/<id:produto_id>")
    def buscar_produto(produto_id):
        return jsonify({"dados": serializar_produto(controller.buscar(produto_id)), "sucesso": True})

    @rotas.post("/produtos")
    def criar_produto():
        produto_id = controller.criar(request.get_json(silent=True))
        return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201

    @rotas.put("/produtos/<id:produto_id>")
    def atualizar_produto(produto_id):
        controller.atualizar(produto_id, request.get_json(silent=True))
        return jsonify({"sucesso": True, "mensagem": "Produto atualizado"})

    @rotas.delete("/produtos/<id:produto_id>")
    def deletar_produto(produto_id):
        controller.deletar(produto_id)
        return jsonify({"sucesso": True, "mensagem": "Produto deletado"})

    return rotas
