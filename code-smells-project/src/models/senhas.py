from werkzeug.security import check_password_hash, generate_password_hash

METODO_DE_HASH = "pbkdf2:sha256"


def gerar_hash(senha):
    return generate_password_hash(senha, method=METODO_DE_HASH)


def senha_confere(senha_hash, senha):
    return senha_hash is not None and check_password_hash(senha_hash, senha)
