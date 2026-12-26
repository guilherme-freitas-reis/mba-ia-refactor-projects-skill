import logging
from datetime import datetime

from models.category import Category
from models.task import (
    DEFAULT_PRIORITY,
    MAX_PRIORITY,
    MAX_TITLE_LENGTH,
    MIN_PRIORITY,
    MIN_TITLE_LENGTH,
    STATUS_PENDING,
    VALID_STATUSES,
    Task,
)
from models.user import User
from utils.errors import NotFoundError, ValidationError
from utils.validation import parse_integer, require_body, require_scalar, validate_description

logger = logging.getLogger(__name__)

DUE_DATE_FORMAT = '%Y-%m-%d'


def _validate_title(title):
    if not isinstance(title, str):
        raise ValidationError('Título inválido')
    if len(title) < MIN_TITLE_LENGTH:
        raise ValidationError('Título muito curto')
    if len(title) > MAX_TITLE_LENGTH:
        raise ValidationError('Título muito longo')
    return title


def _validate_status(status):
    if status not in VALID_STATUSES:
        raise ValidationError('Status inválido')
    return status


def _validate_priority(priority):
    if not isinstance(priority, (int, float)) or not MIN_PRIORITY <= priority <= MAX_PRIORITY:
        raise ValidationError(f'Prioridade deve ser entre {MIN_PRIORITY} e {MAX_PRIORITY}')
    return priority


def _validate_user_id(user_id):
    require_scalar(user_id, 'Usuário inválido')
    if user_id and not User.find(user_id):
        raise NotFoundError('Usuário não encontrado')
    return user_id


def _validate_category_id(category_id):
    require_scalar(category_id, 'Categoria inválida')
    if category_id and not Category.find(category_id):
        raise NotFoundError('Categoria não encontrada')
    return category_id


def _parse_due_date(due_date, error_message):
    if not due_date:
        return None
    try:
        return datetime.strptime(due_date, DUE_DATE_FORMAT)
    except (TypeError, ValueError) as error:
        raise ValidationError(error_message) from error


def _normalize_tags(tags):
    if not tags:
        return None
    if isinstance(tags, list) and all(isinstance(tag, str) for tag in tags):
        return ','.join(tags)
    require_scalar(tags, 'Tags inválidas')
    return tags


FIELD_VALIDATORS = {
    'title': _validate_title,
    'description': validate_description,
    'status': _validate_status,
    'priority': _validate_priority,
    'user_id': _validate_user_id,
    'category_id': _validate_category_id,
}


def _validate_fields(data, due_date_error):
    fields = {name: validate(data[name]) for name, validate in FIELD_VALIDATORS.items() if name in data}
    if 'due_date' in data:
        fields['due_date'] = _parse_due_date(data['due_date'], due_date_error)
    if 'tags' in data:
        fields['tags'] = _normalize_tags(data['tags'])
    return fields


def list_tasks():
    return Task.find_all_with_relations()


def get_task(task_id):
    task = Task.find(task_id)
    if not task:
        raise NotFoundError('Task não encontrada')
    return task


def create_task(data):
    require_body(data)
    if not data.get('title'):
        raise ValidationError('Título é obrigatório')

    defaults = {'description': '', 'status': STATUS_PENDING, 'priority': DEFAULT_PRIORITY}
    task = Task()
    task.assign(_validate_fields({**defaults, **data}, 'Formato de data inválido. Use YYYY-MM-DD'))
    task.save()
    logger.info('Task criada: %s', task.id)
    return task


def update_task(task, data):
    require_body(data)
    task.assign(_validate_fields(data, 'Formato de data inválido'))
    task.touch()
    task.save()
    logger.info('Task atualizada: %s', task.id)
    return task


def delete_task(task_id):
    get_task(task_id).delete()
    logger.info('Task deletada: %s', task_id)


def search_tasks(text, status, priority, user_id):
    filters = {}
    if status:
        filters['status'] = status
    if priority:
        filters['priority'] = parse_integer(priority, 'Prioridade inválida')
    if user_id:
        filters['user_id'] = parse_integer(user_id, 'Usuário inválido')
    return Task.search(text, **filters)


def get_statistics():
    return Task.statistics()
