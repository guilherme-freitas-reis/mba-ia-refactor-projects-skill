import logging
import re

from models.task import Task
from models.user import EMAIL_PATTERN, MIN_PASSWORD_LENGTH, ROLE_USER, VALID_ROLES, User
from utils.errors import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnauthenticatedError,
    ValidationError,
)
from utils.validation import require_body, validate_name

logger = logging.getLogger(__name__)


def _validate_email(email):
    if not isinstance(email, str) or not re.match(EMAIL_PATTERN, email):
        raise ValidationError('Email inválido')
    return email


def _ensure_email_available(email, user_id=None):
    existing = User.find_by_email(email)
    if existing and existing.id != user_id:
        raise ConflictError('Email já cadastrado')


def _validate_password(password, short_message):
    if not isinstance(password, str):
        raise ValidationError('Senha inválida')
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValidationError(short_message)
    return password


def _validate_role(role):
    if role not in VALID_ROLES:
        raise ValidationError('Role inválido')
    return role


def _validate_active(active):
    if active not in (True, False, None):
        raise ValidationError('Campo active inválido')
    return active


def _require_permission(actor, allowed):
    if actor is None:
        raise UnauthenticatedError('Autenticação necessária')
    if not allowed:
        raise ForbiddenError('Acesso negado')


def _authorize_account_changes(user, fields, password, actor):
    is_admin = actor is not None and actor.is_admin()
    changes_role = 'role' in fields and fields['role'] != user.role
    reactivates = bool(fields.get('active')) and not user.active
    if changes_role or reactivates:
        _require_permission(actor, is_admin)
    if password is not None:
        _require_permission(actor, is_admin or actor is user)


def list_users():
    return User.find_all(), Task.count_by_user()


def get_user(user_id):
    user = User.find(user_id)
    if not user:
        raise NotFoundError('Usuário não encontrado')
    return user


def get_user_tasks(user_id):
    return Task.find_by_user(get_user(user_id).id)


def create_user(data, actor):
    require_body(data)
    for field, message in (
        ('name', 'Nome é obrigatório'),
        ('email', 'Email é obrigatório'),
        ('password', 'Senha é obrigatória'),
    ):
        if not data.get(field):
            raise ValidationError(message)

    fields = {'name': validate_name(data['name']), 'email': _validate_email(data['email'])}
    password = _validate_password(data['password'], f'Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres')
    _ensure_email_available(fields['email'])
    fields['role'] = _validate_role(data.get('role', ROLE_USER))
    if fields['role'] != ROLE_USER:
        _require_permission(actor, actor is not None and actor.is_admin())

    user = User()
    user.assign(fields)
    user.set_password(password)
    user.save()
    logger.info('Usuário criado: %s', user.id)
    return user


def update_user(user, data, actor):
    require_body(data)
    fields = {}
    password = None
    if 'name' in data:
        fields['name'] = validate_name(data['name'])
    if 'email' in data:
        fields['email'] = _validate_email(data['email'])
        _ensure_email_available(fields['email'], user.id)
    if 'password' in data:
        password = _validate_password(data['password'], 'Senha muito curta')
    if 'role' in data:
        fields['role'] = _validate_role(data['role'])
    if 'active' in data:
        fields['active'] = _validate_active(data['active'])
    _authorize_account_changes(user, fields, password, actor)

    user.assign(fields)
    if password is not None:
        user.set_password(password)
    user.save()
    logger.info('Usuário atualizado: %s', user.id)
    return user


def delete_user(user_id):
    get_user(user_id).delete()
    logger.info('Usuário deletado: %s', user_id)


def login(data):
    require_body(data)
    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        raise ValidationError('Email e senha são obrigatórios')

    has_valid_types = isinstance(email, str) and isinstance(password, str)
    user = User.find_by_email(email) if has_valid_types else None
    if not user or not user.check_password(password):
        raise UnauthenticatedError('Credenciais inválidas')
    if not user.active:
        raise ForbiddenError('Usuário inativo')
    return user
