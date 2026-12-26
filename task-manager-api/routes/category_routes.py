from flask import Blueprint, jsonify, request

from controllers import category_controller
from routes.serializers import serialize_category

category_bp = Blueprint('categories', __name__)


@category_bp.route('/categories', methods=['GET'])
def get_categories():
    categories, task_counts = category_controller.list_categories()
    return jsonify([
        {**serialize_category(category), 'task_count': task_counts.get(category.id, 0)}
        for category in categories
    ]), 200


@category_bp.route('/categories', methods=['POST'])
def create_category():
    return jsonify(serialize_category(category_controller.create_category(request.get_json()))), 201


@category_bp.route('/categories/<int:category_id>', methods=['PUT'])
def update_category(category_id):
    category = category_controller.get_category(category_id)
    return jsonify(serialize_category(category_controller.update_category(category, request.get_json()))), 200


@category_bp.route('/categories/<int:category_id>', methods=['DELETE'])
def delete_category(category_id):
    category_controller.delete_category(category_id)
    return jsonify({'message': 'Categoria deletada'}), 200
