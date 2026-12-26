import sqlite3
from contextlib import closing

from src.models.banco import abrir_conexao_somente_leitura
from src.models.erros import BancoIndisponivel, ErroDeValidacao

ACOES_DE_LEITURA = (
    sqlite3.SQLITE_SELECT,
    sqlite3.SQLITE_READ,
    sqlite3.SQLITE_FUNCTION,
    sqlite3.SQLITE_RECURSIVE,
)
COLUNA_PROTEGIDA = ("usuarios", "senha")


def autorizar_leitura(acao, tabela, coluna, _banco, _origem):
    if acao == sqlite3.SQLITE_READ and (tabela, coluna) == COLUNA_PROTEGIDA:
        return sqlite3.SQLITE_IGNORE
    return sqlite3.SQLITE_OK if acao in ACOES_DE_LEITURA else sqlite3.SQLITE_DENY


class SistemaModel:
    def __init__(self, obter_conexao, caminho_do_banco):
        self._obter_conexao = obter_conexao
        self._caminho_do_banco = caminho_do_banco

    def contar_registros(self):
        try:
            contagens = self._obter_conexao().execute(
                """
                SELECT (SELECT COUNT(*) FROM produtos) AS produtos,
                       (SELECT COUNT(*) FROM usuarios) AS usuarios,
                       (SELECT COUNT(*) FROM pedidos) AS pedidos
                """
            ).fetchone()
        except sqlite3.Error as erro:
            raise BancoIndisponivel("Banco de dados indisponível") from erro
        return dict(contagens)

    def resetar(self):
        with self._obter_conexao() as conexao:
            conexao.execute("DELETE FROM itens_pedido")
            conexao.execute("DELETE FROM pedidos")
            conexao.execute("DELETE FROM produtos")
            conexao.execute("DELETE FROM usuarios")

    def consultar(self, consulta):
        with closing(abrir_conexao_somente_leitura(self._caminho_do_banco)) as conexao:
            conexao.set_authorizer(autorizar_leitura)
            try:
                return [dict(linha) for linha in conexao.execute(consulta)]
            except (sqlite3.Error, sqlite3.Warning) as erro:
                raise ErroDeValidacao("Consulta inválida") from erro
