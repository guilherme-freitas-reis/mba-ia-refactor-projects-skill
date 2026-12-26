from collections import defaultdict

from src.models.erros import PedidoRecusado

STATUS_PENDENTE = "pendente"
STATUS_APROVADO = "aprovado"
STATUS_ENVIADO = "enviado"
STATUS_ENTREGUE = "entregue"
STATUS_CANCELADO = "cancelado"
STATUS_VALIDOS = (
    STATUS_PENDENTE,
    STATUS_APROVADO,
    STATUS_ENVIADO,
    STATUS_ENTREGUE,
    STATUS_CANCELADO,
)

FAIXAS_DE_DESCONTO = ((10000, 0.1), (5000, 0.05), (1000, 0.02))
PRODUTO_REMOVIDO = "Desconhecido"


def calcular_desconto(faturamento):
    for minimo, taxa in FAIXAS_DE_DESCONTO:
        if faturamento > minimo:
            return faturamento * taxa
    return 0


def calcular_total(itens, produtos):
    total = 0
    reservado = defaultdict(int)
    for item in itens:
        produto_id = item["produto_id"]
        produto = produtos.get(produto_id)
        if produto is None:
            raise PedidoRecusado(f"Produto {produto_id} não encontrado", sucesso=False)
        reservado[produto_id] += item["quantidade"]
        if produto["estoque"] < reservado[produto_id]:
            raise PedidoRecusado(f"Estoque insuficiente para {produto['nome']}", sucesso=False)
        total += produto["preco"] * item["quantidade"]
    return total


def montar_relatorio(resumo):
    faturamento = resumo["faturamento"]
    total_pedidos = resumo["total_pedidos"]
    desconto = calcular_desconto(faturamento)
    return {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": resumo["pendentes"],
        "pedidos_aprovados": resumo["aprovados"],
        "pedidos_cancelados": resumo["cancelados"],
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0,
    }


class PedidoModel:
    def __init__(self, obter_conexao):
        self._obter_conexao = obter_conexao

    def criar(self, usuario_id, itens):
        with self._obter_conexao() as conexao:
            conexao.execute("BEGIN IMMEDIATE")
            produtos = self._buscar_produtos(conexao, {item["produto_id"] for item in itens})
            total = calcular_total(itens, produtos)
            pedido_id = conexao.execute(
                "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
                (usuario_id, STATUS_PENDENTE, total),
            ).lastrowid
            conexao.executemany(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) "
                "VALUES (?, ?, ?, ?)",
                [
                    (pedido_id, item["produto_id"], item["quantidade"], produtos[item["produto_id"]]["preco"])
                    for item in itens
                ],
            )
            conexao.executemany(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                [(item["quantidade"], item["produto_id"]) for item in itens],
            )
        return {"pedido_id": pedido_id, "total": total}

    def listar(self):
        return self._agrupar_itens(self._consultar_com_itens())

    def listar_por_usuario(self, usuario_id):
        return self._agrupar_itens(self._consultar_com_itens("WHERE p.usuario_id = ?", (usuario_id,)))

    def atualizar_status(self, pedido_id, status):
        with self._obter_conexao() as conexao:
            return conexao.execute(
                "UPDATE pedidos SET status = ? WHERE id = ?", (status, pedido_id)
            ).rowcount > 0

    def relatorio_de_vendas(self):
        resumo = self._obter_conexao().execute(
            """
            SELECT COUNT(*) AS total_pedidos,
                   COALESCE(SUM(total), 0) AS faturamento,
                   COUNT(CASE WHEN status = ? THEN 1 END) AS pendentes,
                   COUNT(CASE WHEN status = ? THEN 1 END) AS aprovados,
                   COUNT(CASE WHEN status = ? THEN 1 END) AS cancelados
            FROM pedidos
            """,
            (STATUS_PENDENTE, STATUS_APROVADO, STATUS_CANCELADO),
        ).fetchone()
        return montar_relatorio(resumo)

    @staticmethod
    def _buscar_produtos(conexao, produto_ids):
        marcadores = ", ".join("?" * len(produto_ids))
        produtos = conexao.execute(
            f"SELECT id, nome, preco, estoque FROM produtos WHERE id IN ({marcadores})",
            tuple(produto_ids),
        )
        return {produto["id"]: produto for produto in produtos}

    def _consultar_com_itens(self, filtro="", valores=()):
        return self._obter_conexao().execute(
            f"""
            SELECT p.id, p.usuario_id, p.status, p.total, p.criado_em,
                   i.id AS item_id, i.produto_id, i.quantidade, i.preco_unitario,
                   pr.id AS produto_existente, pr.nome AS produto_nome
            FROM pedidos p
            LEFT JOIN itens_pedido i ON i.pedido_id = p.id
            LEFT JOIN produtos pr ON pr.id = i.produto_id
            {filtro}
            ORDER BY p.id, i.id
            """,
            valores,
        )

    @staticmethod
    def _agrupar_itens(linhas):
        pedidos = {}
        for linha in linhas:
            pedido = pedidos.setdefault(
                linha["id"],
                {
                    "id": linha["id"],
                    "usuario_id": linha["usuario_id"],
                    "status": linha["status"],
                    "total": linha["total"],
                    "criado_em": linha["criado_em"],
                    "itens": [],
                },
            )
            if linha["item_id"] is not None:
                produto_removido = linha["produto_existente"] is None
                pedido["itens"].append({
                    "produto_id": linha["produto_id"],
                    "produto_nome": PRODUTO_REMOVIDO if produto_removido else linha["produto_nome"],
                    "quantidade": linha["quantidade"],
                    "preco_unitario": linha["preco_unitario"],
                })
        return list(pedidos.values())
