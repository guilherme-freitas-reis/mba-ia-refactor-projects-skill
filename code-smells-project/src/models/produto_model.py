CATEGORIAS_VALIDAS = ("informatica", "moveis", "vestuario", "geral", "eletronicos", "livros")
CATEGORIA_PADRAO = "geral"
TAMANHO_MINIMO_NOME = 2
TAMANHO_MAXIMO_NOME = 200


class ProdutoModel:
    def __init__(self, obter_conexao):
        self._obter_conexao = obter_conexao

    def listar(self):
        return self._obter_conexao().execute("SELECT * FROM produtos").fetchall()

    def buscar_por_id(self, produto_id):
        return self._obter_conexao().execute(
            "SELECT * FROM produtos WHERE id = ?", (produto_id,)
        ).fetchone()

    def pesquisar(self, termo, categoria, preco_min, preco_max):
        condicoes, valores = ["1 = 1"], []
        if termo:
            condicoes.append("(nome LIKE ? OR descricao LIKE ?)")
            valores.extend([f"%{termo}%"] * 2)
        if categoria:
            condicoes.append("categoria = ?")
            valores.append(categoria)
        if preco_min:
            condicoes.append("preco >= ?")
            valores.append(preco_min)
        if preco_max:
            condicoes.append("preco <= ?")
            valores.append(preco_max)
        return self._obter_conexao().execute(
            f"SELECT * FROM produtos WHERE {' AND '.join(condicoes)}", valores
        ).fetchall()

    def criar(self, produto):
        with self._obter_conexao() as conexao:
            return conexao.execute(
                "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) "
                "VALUES (:nome, :descricao, :preco, :estoque, :categoria)",
                produto,
            ).lastrowid

    def atualizar(self, produto_id, produto):
        with self._obter_conexao() as conexao:
            conexao.execute(
                "UPDATE produtos SET nome = :nome, descricao = :descricao, preco = :preco, "
                "estoque = :estoque, categoria = :categoria WHERE id = :id",
                {**produto, "id": produto_id},
            )

    def deletar(self, produto_id):
        with self._obter_conexao() as conexao:
            return conexao.execute("DELETE FROM produtos WHERE id = ?", (produto_id,)).rowcount > 0
