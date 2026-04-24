from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app import db
from app.models import Category
from app.utils import handle_db_operation
from datetime import datetime

category_bp = Blueprint('category', __name__)

ALLOWED_SORT_FIELDS = ['id', 'name', 'created_at', 'updated_at']

@category_bp.route('', methods=['GET'])
def get_categories():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    sort_by = request.args.get('sort_by', 'created_at')
    sort_order = request.args.get('sort_order', 'desc')
    
    if sort_by not in ALLOWED_SORT_FIELDS:
        sort_by = 'created_at'
    if sort_order not in ['asc', 'desc']:
        sort_order = 'desc'
    
    query = Category.query.filter_by(is_deleted=False)
    
    if sort_order == 'desc':
        query = query.order_by(getattr(Category, sort_by).desc())
    else:
        query = query.order_by(getattr(Category, sort_by).asc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'categories': [cat.to_dict() for cat in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page
    }), 200

@category_bp.route('/<int:category_id>', methods=['GET'])
def get_category(category_id):
    category = Category.query.filter_by(id=category_id, is_deleted=False).first()
    if not category:
        return jsonify({'message': '分类不存在'}), 404
    return jsonify(category.to_dict()), 200

@category_bp.route('', methods=['POST'])
@jwt_required()
@handle_db_operation
def create_category():
    data = request.get_json()
    
    if not data or not data.get('name'):
        return jsonify({'message': '缺少必要的字段'}), 400
    
    if Category.query.filter_by(name=data['name'], is_deleted=False).first():
        return jsonify({'message': '分类名称已存在'}), 400
    
    category = Category(
        name=data['name'],
        description=data.get('description')
    )
    
    db.session.add(category)
    db.session.commit()
    
    return jsonify({
        'message': '分类创建成功',
        'category': category.to_dict()
    }), 201

@category_bp.route('/<int:category_id>', methods=['PUT'])
@jwt_required()
@handle_db_operation
def update_category(category_id):
    category = Category.query.filter_by(id=category_id, is_deleted=False).first()
    if not category:
        return jsonify({'message': '分类不存在'}), 404
    
    data = request.get_json()
    
    if data.get('name'):
        if data['name'] != category.name and Category.query.filter_by(name=data['name'], is_deleted=False).first():
            return jsonify({'message': '分类名称已存在'}), 400
        category.name = data['name']
    
    if 'description' in data:
        category.description = data['description']
    
    db.session.commit()
    
    return jsonify({
        'message': '分类更新成功',
        'category': category.to_dict()
    }), 200

@category_bp.route('/<int:category_id>', methods=['DELETE'])
@jwt_required()
@handle_db_operation
def delete_category(category_id):
    category = Category.query.filter_by(id=category_id, is_deleted=False).first()
    if not category:
        return jsonify({'message': '分类不存在'}), 404
    
    active_items = [item for item in category.items if not item.is_deleted]
    if active_items:
        return jsonify({'message': '该分类下存在物品，无法删除'}), 400
    
    category.is_deleted = True
    category.deleted_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'message': '分类已删除（逻辑删除）'}), 200
