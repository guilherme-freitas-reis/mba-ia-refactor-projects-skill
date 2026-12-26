import logging

from flask import Flask
from flask_cors import CORS

from src.config.settings import carregar_config
from src.controllers.pedido_controller import PedidoController
from src.controllers.produto_controller import ProdutoController
from src.controllers.sistema_controller import SistemaController
from src.controllers.usuario_controller import UsuarioController
from src.middlewares.autenticacao import criar_exigencia_de_admin
from src.middlewares.conexao import registrar_conexao
from src.middlewares.erros import registrar_tratamento_de_erros
from src.models.banco import inicializar_banco
from src.models.notificador import Notificador
from src.models.pedido_model import PedidoModel
from src.models.produto_model import ProdutoModel
from src.models.sistema_model import SistemaModel
from src.models.usuario_model import UsuarioModel
from src.views.conversores import IdConverter
from src.views.pedido_routes import criar_rotas_de_pedido
from src.views.produto_routes import criar_rotas_de_produto
from src.views.sistema_routes import criar_rotas_de_sistema
from src.views.usuario_routes import criar_rotas_de_usuario


def create_app(config=None):
    config = config or carregar_config()
    app = Flask(__name__)
    app.url_map.converters["id"] = IdConverter
    CORS(app, origins=list(config.cors_origins))

    inicializar_banco(config.database_path)
    obter_conexao = registrar_conexao(app, config.database_path)
    registrar_tratamento_de_erros(app)

    produtos = ProdutoController(ProdutoModel(obter_conexao))
    usuarios = UsuarioController(UsuarioModel(obter_conexao))
    pedidos = PedidoController(PedidoModel(obter_conexao), Notificador())
    sistema = SistemaController(SistemaModel(obter_conexao, config.database_path))
    exigir_admin = criar_exigencia_de_admin(config.admin_token)

    app.register_blueprint(criar_rotas_de_produto(produtos))
    app.register_blueprint(criar_rotas_de_usuario(usuarios))
    app.register_blueprint(criar_rotas_de_pedido(pedidos))
    app.register_blueprint(criar_rotas_de_sistema(sistema, exigir_admin, config.ambiente))
    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    config = carregar_config()
    create_app(config).run(host=config.host, port=config.port, debug=config.debug)
