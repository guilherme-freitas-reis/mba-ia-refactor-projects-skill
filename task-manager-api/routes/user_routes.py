from flask import Blueprint, jsonify, request

from controllers import user_controller
from middlewares.auth import current_user, issue_token
from routes.serializers import serialize_task, serialize_user, serialize_user_task

user_bp = Blueprint('users', __name__)


@user_bp.route('/users', methods=['GET'])
def get_users():
    users, task_counts = user_controller.list_users()
    return jsonify([{**serialize_user(user), 'task_count': task_counts.get(user.id, 0)} for user in users]), 200


@user_bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = user_controller.get_user(user_id)
    tasks = user_controller.get_user_tasks(user_id)
    return jsonify({**serialize_user(user), 'tasks': [serialize_task(task) for task in tasks]}), 200


@user_bp.route('/users', methods=['POST'])
def create_user():
    user = user_controller.create_user(request.get_json(), current_user())
    return jsonify(serialize_user(user)), 201


@user_bp.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = user_controller.get_user(user_id)
    updated = user_controller.update_user(user, request.get_json(), current_user())
    return jsonify(serialize_user(updated)), 200


@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    user_controller.delete_user(user_id)
    return jsonify({'message': 'Usuário deletado com sucesso'}), 200


@user_bp.route('/users/<int:user_id>/tasks', methods=['GET'])
def get_user_tasks(user_id):
    return jsonify([serialize_user_task(task) for task in user_controller.get_user_tasks(user_id)]), 200


@user_bp.route('/login', methods=['POST'])
def login():
    user = user_controller.login(request.get_json())
    return jsonify({
        'message': 'Login realizado com sucesso',
        'user': serialize_user(user),
        'token': issue_token(user),
    }), 200
