from utils.errors import ValidationError


def require_body(data):
    if not data or not isinstance(data, dict):
        raise ValidationError('Dados inválidos')


def require_scalar(value, message):
    if isinstance(value, (dict, list)):
        raise ValidationError(message)


def validate_name(name):
    if name is None:
        raise ValidationError('Nome é obrigatório')
    require_scalar(name, 'Nome inválido')
    return name


def validate_description(description):
    require_scalar(description, 'Descrição inválida')
    return description


def parse_integer(value, message):
    try:
        return int(value)
    except ValueError as error:
        raise ValidationError(message) from error
