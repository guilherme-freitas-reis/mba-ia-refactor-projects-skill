import sqlite3
from pathlib import Path

from src.models.senhas import gerar_hash

VERSAO_COM_SENHAS_EM_HASH = 1

TABELAS = (
    """
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        descricao TEXT,
        preco REAL,
        estoque INTEGER,
        categoria TEXT,
        ativo INTEGER DEFAULT 1,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        email TEXT,
        senha TEXT,
        tipo TEXT DEFAULT 'cliente',
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS pedidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER,
        status TEXT DEFAULT 'pendente',
        total REAL,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS itens_pedido (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pedido_id INTEGER,
        produto_id INTEGER,
        quantidade INTEGER,
        preco_unitario REAL
    )
    """,
)

PRODUTOS_DE_EXEMPLO = (
    ("Notebook Gamer", "Notebook potente para jogos", 5999.99, 10, "informatica"),
    ("Mouse Wireless", "Mouse sem fio ergonômico", 89.90, 50, "informatica"),
    ("Teclado Mecânico", "Teclado mecânico RGB", 299.90, 30, "informatica"),
    ("Monitor 27''", "Monitor 27 polegadas 144hz", 1899.90, 15, "informatica"),
    ("Headset Gamer", "Headset com microfone", 199.90, 25, "informatica"),
    ("Cadeira Gamer", "Cadeira ergonômica", 1299.90, 8, "moveis"),
    ("Webcam HD", "Webcam 1080p", 249.90, 20, "informatica"),
    ("Hub USB", "Hub USB 3.0 7 portas", 79.90, 40, "informatica"),
    ("SSD 1TB", "SSD NVMe 1TB", 449.90, 35, "informatica"),
    ("Camiseta Dev", "Camiseta estampa código", 59.90, 100, "vestuario"),
)

USUARIOS_DE_EXEMPLO = (
    ("Admin", "admin@loja.com", "admin123", "admin"),
    ("João Silva", "joao@email.com", "123456", "cliente"),
    ("Maria Santos", "maria@email.com", "senha123", "cliente"),
)


def abrir_conexao(caminho):
    conexao = sqlite3.connect(caminho)
    conexao.row_factory = sqlite3.Row
    return conexao


def abrir_conexao_somente_leitura(caminho):
    conexao = sqlite3.connect(f"{Path(caminho).resolve().as_uri()}?mode=ro", uri=True)
    conexao.row_factory = sqlite3.Row
    return conexao


def inicializar_banco(caminho):
    conexao = abrir_conexao(caminho)
    try:
        with conexao:
            conexao.execute("BEGIN IMMEDIATE")
            for tabela in TABELAS:
                conexao.execute(tabela)
            _migrar_senhas(conexao)
            _semear(conexao)
    finally:
        conexao.close()


def _migrar_senhas(conexao):
    versao = conexao.execute("PRAGMA user_version").fetchone()[0]
    if versao >= VERSAO_COM_SENHAS_EM_HASH:
        return
    usuarios = conexao.execute("SELECT id, senha FROM usuarios WHERE senha IS NOT NULL").fetchall()
    conexao.executemany(
        "UPDATE usuarios SET senha = ? WHERE id = ?",
        [(gerar_hash(usuario["senha"]), usuario["id"]) for usuario in usuarios],
    )
    conexao.execute(f"PRAGMA user_version = {VERSAO_COM_SENHAS_EM_HASH}")


def _semear(conexao):
    if _esta_vazia(conexao, "SELECT 1 FROM produtos LIMIT 1"):
        conexao.executemany(
            "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
            PRODUTOS_DE_EXEMPLO,
        )
    if _esta_vazia(conexao, "SELECT 1 FROM usuarios LIMIT 1"):
        conexao.executemany(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            [
                (nome, email, gerar_hash(senha), tipo)
                for nome, email, senha, tipo in USUARIOS_DE_EXEMPLO
            ],
        )


def _esta_vazia(conexao, consulta):
    return conexao.execute(consulta).fetchone() is None
