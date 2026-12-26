from flask import Blueprint, jsonify, request

CAMPOS_DO_LOGIN = ("id", "nome", "email", "tipo")
CAMPOS_PUBLICOS = (*CAMPOS_DO_LOGIN, "criado_em")


def serializar_usuario(usuario, campos=CAMPOS_PUBLICOS):
    return {campo: usuario[campo] for campo in campos}


def criar_rotas_de_usuario(controller):
    rotas = Blueprint("usuarios", __name__)

    @rotas.get("/usuarios")
    def listar_usuarios():
        usuarios = [serializar_usuario(usuario) for usuario in controller.listar()]
        return jsonify({"dados": usuarios, "sucesso": True})

    @rotas.get("/usuarios/<id:usuario_id>")
    def buscar_usuario(usuario_id):
        return jsonify({"dados": serializar_usuario(controller.buscar(usuario_id)), "sucesso": True})

    @rotas.post("/usuarios")
    def criar_usuario():
        usuario_id = controller.criar(request.get_json(silent=True))
        return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201

    @rotas.post("/login")
    def login():
        usuario = controller.login(request.get_json(silent=True))
        return jsonify({
            "dados": serializar_usuario(usuario, CAMPOS_DO_LOGIN),
            "sucesso": True,
            "mensagem": "Login OK",
        })

    return rotas
