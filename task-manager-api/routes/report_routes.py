from flask import Blueprint, jsonify

from controllers import report_controller
from routes.serializers import serialize_overdue_task

report_bp = Blueprint('reports', __name__)


@report_bp.route('/reports/summary', methods=['GET'])
def summary_report():
    summary = report_controller.build_summary()
    overdue_tasks = summary.pop('overdue_tasks')
    return jsonify({
        **summary,
        'generated_at': str(summary['generated_at']),
        'overdue': {
            'count': len(overdue_tasks),
            'tasks': [serialize_overdue_task(task) for task in overdue_tasks],
        },
    }), 200


@report_bp.route('/reports/user/<int:user_id>', methods=['GET'])
def user_report(user_id):
    user, statistics = report_controller.build_user_report(user_id)
    return jsonify({
        'user': {'id': user.id, 'name': user.name, 'email': user.email},
        'statistics': statistics,
    }), 200
