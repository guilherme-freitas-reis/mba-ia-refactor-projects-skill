import logging

from src.controllers.validacao import (
    converter_preco,
    exigir_numero,
    exigir_objeto_preenchido,
    exigir_texto,
)
from src.models.erros import ErroDeValidacao, NaoEncontrado
from src.models.produto_model import (
    CATEGORIA_PADRAO,
    CATEGORIAS_VALIDAS,
    TAMANHO_MAXIMO_NOME,
    TAMANHO_MINIMO_NOME,
)

logger = logging.getLogger(__name__)

CAMPOS_OBRIGATORIOS = (("nome", "Nome"), ("preco", "Preço"), ("estoque", "Estoque"))


def validar_produto(dados):
    exigir_objeto_preenchido(dados)
    for campo, rotulo in CAMPOS_OBRIGATORIOS:
        if campo not in dados:
            raise ErroDeValidacao(f"{rotulo} é obrigatório")

    produto = {
        "nome": exigir_texto(dados["nome"], "Nome inválido"),
        "descricao": exigir_texto(dados.get("descricao", ""), "Descrição inválida"),
        "preco": exigir_numero(dados["preco"], "Preço inválido"),
        "estoque": exigir_numero(dados["estoque"], "Estoque inválido"),
        "categoria": dados.get("categoria", CATEGORIA_PADRAO),
    }
    if produto["preco"] < 0:
        raise ErroDeValidacao("Preço não pode ser negativo")
    if produto["estoque"] < 0:
        raise ErroDeValidacao("Estoque não pode ser negativo")
    if len(produto["nome"]) < TAMANHO_MINIMO_NOME:
        raise ErroDeValidacao("Nome muito curto")
    if len(produto["nome"]) > TAMANHO_MAXIMO_NOME:
        raise ErroDeValidacao("Nome muito longo")
    if produto["categoria"] not in CATEGORIAS_VALIDAS:
        raise ErroDeValidacao(f"Categoria inválida. Válidas: {list(CATEGORIAS_VALIDAS)}")
    return produto


class ProdutoController:
    def __init__(self, produtos):
        self._produtos = produtos

    def listar(self):
        return self._produtos.listar()

    def buscar(self, produto_id):
        produto = self._produtos.buscar_por_id(produto_id)
        if produto is None:
            raise NaoEncontrado("Produto não encontrado", sucesso=False)
        return produto

    def pesquisar(self, termo, categoria, preco_min, preco_max):
        return self._produtos.pesquisar(
            termo,
            categoria,
            converter_preco(preco_min, "Preço mínimo inválido"),
            converter_preco(preco_max, "Preço máximo inválido"),
        )

    def criar(self, dados):
        produto_id = self._produtos.criar(validar_produto(dados))
        logger.info("Produto %s criado", produto_id)
        return produto_id

    def atualizar(self, produto_id, dados):
        if self._produtos.buscar_por_id(produto_id) is None:
            raise NaoEncontrado("Produto não encontrado")
        self._produtos.atualizar(produto_id, validar_produto(dados))
        logger.info("Produto %s atualizado", produto_id)

    def deletar(self, produto_id):
        if not self._produtos.deletar(produto_id):
            raise NaoEncontrado("Produto não encontrado")
        logger.info("Produto %s deletado", produto_id)
