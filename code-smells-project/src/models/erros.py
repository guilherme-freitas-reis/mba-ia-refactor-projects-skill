class ErroDeDominio(Exception):
    def __init__(self, mensagem, **campos):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.campos = campos


class ErroDeValidacao(ErroDeDominio):
    pass


class NaoEncontrado(ErroDeDominio):
    pass


class PedidoRecusado(ErroDeDominio):
    pass


class CredenciaisInvalidas(ErroDeDominio):
    pass


class AcessoNegado(ErroDeDominio):
    pass


class BancoIndisponivel(ErroDeDominio):
    pass
