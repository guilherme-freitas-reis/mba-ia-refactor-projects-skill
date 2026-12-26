import logging

from src.controllers.validacao import exigir_objeto, exigir_objeto_preenchido, exigir_texto
from src.models.erros import CredenciaisInvalidas, ErroDeValidacao, NaoEncontrado

logger = logging.getLogger(__name__)


def extrair_textos(dados, campos, mensagem_ausente):
    valores = [dados.get(campo, "") for campo in campos]
    if not all(valores):
        raise ErroDeValidacao(mensagem_ausente)
    return [exigir_texto(valor, "Dados inválidos") for valor in valores]


class UsuarioController:
    def __init__(self, usuarios):
        self._usuarios = usuarios

    def listar(self):
        return self._usuarios.listar()

    def buscar(self, usuario_id):
        usuario = self._usuarios.buscar_por_id(usuario_id)
        if usuario is None:
            raise NaoEncontrado("Usuário não encontrado")
        return usuario

    def criar(self, dados):
        nome, email, senha = extrair_textos(
            exigir_objeto_preenchido(dados),
            ("nome", "email", "senha"),
            "Nome, email e senha são obrigatórios",
        )
        usuario_id = self._usuarios.criar(nome, email, senha)
        logger.info("Usuário %s criado", usuario_id)
        return usuario_id

    def login(self, dados):
        email, senha = extrair_textos(
            exigir_objeto(dados), ("email", "senha"), "Email e senha são obrigatórios"
        )
        usuario = self._usuarios.autenticar(email, senha)
        if usuario is None:
            logger.warning("Login recusado")
            raise CredenciaisInvalidas("Email ou senha inválidos", sucesso=False)
        logger.info("Login do usuário %s", usuario["id"])
        return usuario
