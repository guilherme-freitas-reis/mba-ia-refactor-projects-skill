import logging
import re

from models.category import COLOR_PATTERN, DEFAULT_COLOR, Category
from models.task import Task
from utils.errors import NotFoundError, ValidationError
from utils.validation import require_body, validate_description, validate_name

logger = logging.getLogger(__name__)


def _validate_color(color):
    if color is not None and not (isinstance(color, str) and re.fullmatch(COLOR_PATTERN, color)):
        raise ValidationError('Cor inválida. Use #RRGGBB')
    return color


FIELD_VALIDATORS = {
    'name': validate_name,
    'description': validate_description,
    'color': _validate_color,
}


def _validate_fields(data):
    return {name: validate(data[name]) for name, validate in FIELD_VALIDATORS.items() if name in data}


def list_categories():
    return Category.find_all(), Task.count_by_category()


def get_category(category_id):
    category = Category.find(category_id)
    if not category:
        raise NotFoundError('Categoria não encontrada')
    return category


def create_category(data):
    require_body(data)
    if not data.get('name'):
        raise ValidationError('Nome é obrigatório')

    category = Category()
    category.assign(_validate_fields({'description': '', 'color': DEFAULT_COLOR, **data}))
    category.save()
    logger.info('Categoria criada: %s', category.id)
    return category


def update_category(category, data):
    if data != {}:
        require_body(data)
    category.assign(_validate_fields(data))
    category.save()
    logger.info('Categoria atualizada: %s', category.id)
    return category


def delete_category(category_id):
    get_category(category_id).delete()
    logger.info('Categoria deletada: %s', category_id)
