from flask import current_app, request
from itsdangerous import BadSignature, URLSafeTimedSerializer

from models.user import User

TOKEN_SALT = 'auth-token'
TOKEN_PREFIX = 'Bearer '


def _serializer():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt=TOKEN_SALT)


def issue_token(user):
    return _serializer().dumps(user.id)


def current_user():
    header = request.headers.get('Authorization', '')
    if not header.startswith(TOKEN_PREFIX):
        return None
    try:
        user_id = _serializer().loads(
            header[len(TOKEN_PREFIX):], max_age=current_app.config['TOKEN_MAX_AGE_SECONDS']
        )
    except BadSignature:
        return None
    user = User.find(user_id)
    return user if user and user.active else None
