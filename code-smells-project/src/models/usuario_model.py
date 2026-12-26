from src.models.senhas import gerar_hash, senha_confere

TIPO_PADRAO = "cliente"


class UsuarioModel:
    def __init__(self, obter_conexao):
        self._obter_conexao = obter_conexao

    def listar(self):
        return self._obter_conexao().execute(
            "SELECT id, nome, email, tipo, criado_em FROM usuarios"
        ).fetchall()

    def buscar_por_id(self, usuario_id):
        return self._obter_conexao().execute(
            "SELECT id, nome, email, tipo, criado_em FROM usuarios WHERE id = ?", (usuario_id,)
        ).fetchone()

    def criar(self, nome, email, senha):
        senha_hash = gerar_hash(senha)
        with self._obter_conexao() as conexao:
            return conexao.execute(
                "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
                (nome, email, senha_hash, TIPO_PADRAO),
            ).lastrowid

    def autenticar(self, email, senha):
        candidatos = self._obter_conexao().execute(
            "SELECT id, nome, email, tipo, senha FROM usuarios WHERE email = ?", (email,)
        )
        return next((usuario for usuario in candidatos if senha_confere(usuario["senha"], senha)), None)
