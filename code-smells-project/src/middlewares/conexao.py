from flask import g

from src.models.banco import abrir_conexao


def registrar_conexao(app, caminho_do_banco):
    def obter_conexao():
        if "conexao" not in g:
            g.conexao = abrir_conexao(caminho_do_banco)
        return g.conexao

    @app.teardown_appcontext
    def fechar_conexao(_erro):
        conexao = g.pop("conexao", None)
        if conexao is not None:
            conexao.close()

    return obter_conexao
