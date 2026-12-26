from collections import Counter

from database import db
from models.base import BaseModel
from utils.clock import utc_now
from utils.numbers import calculate_percentage

STATUS_PENDING = 'pending'
STATUS_IN_PROGRESS = 'in_progress'
STATUS_DONE = 'done'
STATUS_CANCELLED = 'cancelled'
VALID_STATUSES = (STATUS_PENDING, STATUS_IN_PROGRESS, STATUS_DONE, STATUS_CANCELLED)
CLOSED_STATUSES = (STATUS_DONE, STATUS_CANCELLED)
MIN_TITLE_LENGTH = 3
MAX_TITLE_LENGTH = 200
MIN_PRIORITY = 1
MAX_PRIORITY = 5
DEFAULT_PRIORITY = 3
HIGH_PRIORITY_LIMIT = 2
PRIORITY_LABELS = {1: 'critical', 2: 'high', 3: 'medium', 4: 'low', 5: 'minimal'}


class Task(BaseModel):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=STATUS_PENDING)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship('User', back_populates='tasks')
    category = db.relationship('Category', backref='tasks')

    @classmethod
    def find_all_with_relations(cls):
        query = db.select(cls).options(db.joinedload(cls.user), db.joinedload(cls.category)).order_by(cls.id)
        return db.session.scalars(query).all()

    @classmethod
    def find_by_user(cls, user_id):
        return db.session.scalars(db.select(cls).filter_by(user_id=user_id).order_by(cls.id)).all()

    @classmethod
    def search(cls, text=None, **filters):
        query = db.select(cls).filter_by(**filters).order_by(cls.id)
        if text:
            query = query.where(db.or_(cls.title.like(f'%{text}%'), cls.description.like(f'%{text}%')))
        return db.session.scalars(query).all()

    @classmethod
    def find_overdue(cls):
        tasks = db.session.scalars(db.select(cls).where(cls.due_date.is_not(None)).order_by(cls.id))
        return [task for task in tasks if task.is_overdue()]

    @classmethod
    def _count_by(cls, column):
        return dict(db.session.execute(db.select(column, db.func.count(cls.id)).group_by(column)).all())

    @classmethod
    def count_by_status(cls):
        totals = cls._count_by(cls.status)
        return {status: totals.get(status, 0) for status in VALID_STATUSES}

    @classmethod
    def count_by_priority(cls):
        totals = cls._count_by(cls.priority)
        return {label: totals.get(priority, 0) for priority, label in PRIORITY_LABELS.items()}

    @classmethod
    def count_by_category(cls):
        return cls._count_by(cls.category_id)

    @classmethod
    def count_by_user(cls):
        return cls._count_by(cls.user_id)

    @classmethod
    def count_done_by_user(cls):
        query = (
            db.select(cls.user_id, db.func.count(cls.id))
            .where(cls.status == STATUS_DONE)
            .group_by(cls.user_id)
        )
        return dict(db.session.execute(query).all())

    @classmethod
    def count_created_since(cls, moment):
        return db.session.scalar(db.select(db.func.count(cls.id)).where(cls.created_at >= moment))

    @classmethod
    def count_done_since(cls, moment):
        query = db.select(db.func.count(cls.id)).where(cls.status == STATUS_DONE, cls.updated_at >= moment)
        return db.session.scalar(query)

    @classmethod
    def statistics(cls):
        by_status = cls.count_by_status()
        total = cls.count()
        return {
            **by_status,
            'total': total,
            'overdue': len(cls.find_overdue()),
            'completion_rate': calculate_percentage(by_status[STATUS_DONE], total),
        }

    @classmethod
    def user_statistics(cls, user_id):
        tasks = cls.find_by_user(user_id)
        totals = Counter(task.status for task in tasks)
        return {
            **{status: totals[status] for status in VALID_STATUSES},
            'total_tasks': len(tasks),
            'overdue': sum(task.is_overdue() for task in tasks),
            'high_priority': sum(task.is_high_priority() for task in tasks),
            'completion_rate': calculate_percentage(totals[STATUS_DONE], len(tasks)),
        }

    def is_overdue(self):
        return self.due_date is not None and self.due_date < utc_now() and self.status not in CLOSED_STATUSES

    def is_high_priority(self):
        return self.priority <= HIGH_PRIORITY_LIMIT

    def days_overdue(self):
        return (utc_now() - self.due_date).days

    def touch(self):
        self.updated_at = utc_now()
