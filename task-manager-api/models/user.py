from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from database import db
from models.base import BaseModel
from utils.clock import utc_now
from utils.errors import ConflictError

ROLE_USER = 'user'
ROLE_ADMIN = 'admin'
ROLE_MANAGER = 'manager'
VALID_ROLES = (ROLE_USER, ROLE_ADMIN, ROLE_MANAGER)
MIN_PASSWORD_LENGTH = 4
EMAIL_PATTERN = r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$'
PASSWORD_HASH_METHOD = 'pbkdf2:sha256'


class User(BaseModel):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=ROLE_USER)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    tasks = db.relationship('Task', back_populates='user', cascade='all, delete')

    @classmethod
    def find_by_email(cls, email):
        return db.session.scalar(db.select(cls).filter_by(email=email))

    def set_password(self, password):
        self.password = generate_password_hash(password, method=PASSWORD_HASH_METHOD)

    def check_password(self, password):
        return check_password_hash(self.password, password)

    def is_admin(self):
        return self.role == ROLE_ADMIN

    def save(self):
        try:
            super().save()
        except IntegrityError as error:
            db.session.rollback()
            raise ConflictError('Email já cadastrado') from error
