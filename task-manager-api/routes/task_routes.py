from flask import Blueprint, jsonify, request

from controllers import task_controller
from routes.serializers import serialize_task, serialize_task_detail, serialize_task_list_item

task_bp = Blueprint('tasks', __name__)


@task_bp.route('/tasks', methods=['GET'])
def get_tasks():
    return jsonify([serialize_task_list_item(task) for task in task_controller.list_tasks()]), 200


@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    return jsonify(serialize_task_detail(task_controller.get_task(task_id))), 200


@task_bp.route('/tasks', methods=['POST'])
def create_task():
    return jsonify(serialize_task(task_controller.create_task(request.get_json()))), 201


@task_bp.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    task = task_controller.get_task(task_id)
    return jsonify(serialize_task(task_controller.update_task(task, request.get_json()))), 200


@task_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    task_controller.delete_task(task_id)
    return jsonify({'message': 'Task deletada com sucesso'}), 200


@task_bp.route('/tasks/search', methods=['GET'])
def search_tasks():
    tasks = task_controller.search_tasks(
        text=request.args.get('q', ''),
        status=request.args.get('status', ''),
        priority=request.args.get('priority', ''),
        user_id=request.args.get('user_id', ''),
    )
    return jsonify([serialize_task(task) for task in tasks]), 200


@task_bp.route('/tasks/stats', methods=['GET'])
def task_stats():
    return jsonify(task_controller.get_statistics()), 200
