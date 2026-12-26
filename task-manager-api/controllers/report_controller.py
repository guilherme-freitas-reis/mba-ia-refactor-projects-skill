from datetime import timedelta

from controllers.user_controller import get_user
from models.category import Category
from models.task import Task
from models.user import User
from utils.clock import utc_now
from utils.numbers import calculate_percentage

RECENT_ACTIVITY_DAYS = 7


def _user_productivity(users):
    totals = Task.count_by_user()
    completed = Task.count_done_by_user()
    return [
        {
            'user_id': user.id,
            'user_name': user.name,
            'total_tasks': totals.get(user.id, 0),
            'completed_tasks': completed.get(user.id, 0),
            'completion_rate': calculate_percentage(completed.get(user.id, 0), totals.get(user.id, 0)),
        }
        for user in users
    ]


def build_summary():
    generated_at = utc_now()
    recent_since = generated_at - timedelta(days=RECENT_ACTIVITY_DAYS)
    users = User.find_all()
    return {
        'generated_at': generated_at,
        'overview': {
            'total_tasks': Task.count(),
            'total_users': len(users),
            'total_categories': Category.count(),
        },
        'tasks_by_status': Task.count_by_status(),
        'tasks_by_priority': Task.count_by_priority(),
        'overdue_tasks': Task.find_overdue(),
        'recent_activity': {
            'tasks_created_last_7_days': Task.count_created_since(recent_since),
            'tasks_completed_last_7_days': Task.count_done_since(recent_since),
        },
        'user_productivity': _user_productivity(users),
    }


def build_user_report(user_id):
    user = get_user(user_id)
    return user, Task.user_statistics(user.id)
