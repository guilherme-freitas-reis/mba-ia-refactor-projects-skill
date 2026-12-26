import math

from src.models.erros import ErroDeValidacao

LIMITE_INTEIRO_SQLITE = 2 ** 63


def exigir_objeto(dados):
    if not isinstance(dados, dict):
        raise ErroDeValidacao("Dados inválidos")
    return dados


def exigir_objeto_preenchido(dados):
    if not dados:
        raise ErroDeValidacao("Dados inválidos")
    return exigir_objeto(dados)


def exigir_texto(valor, mensagem):
    if not isinstance(valor, str):
        raise ErroDeValidacao(mensagem)
    return valor


def exigir_numero(valor, mensagem):
    if not isinstance(valor, (int, float)) or not abs(valor) < LIMITE_INTEIRO_SQLITE:
        raise ErroDeValidacao(mensagem)
    return valor


def exigir_id(valor, mensagem):
    try:
        identificador = int(valor)
    except (TypeError, ValueError, OverflowError):
        raise ErroDeValidacao(mensagem) from None
    if isinstance(valor, float) and valor != identificador:
        raise ErroDeValidacao(mensagem)
    return exigir_numero(identificador, mensagem)


def converter_preco(texto, mensagem):
    if not texto:
        return None
    try:
        preco = float(texto)
    except ValueError:
        raise ErroDeValidacao(mensagem) from None
    if not math.isfinite(preco):
        raise ErroDeValidacao(mensagem)
    return preco
