from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app import db
from app.models import Category

category_bp = Blueprint('category', __name__)

@category_bp.route('', methods=['GET'])
def get_categories():
    categories = Category.query.all()
    return jsonify([category.to_dict() for category in categories]), 200

@category_bp.route('/<int:category_id>', methods=['GET'])
def get_category(category_id):
    category = Category.query.get(category_id)
    if not category:
        return jsonify({'message': '分类不存在'}), 404
    return jsonify(category.to_dict()), 200

@category_bp.route('', methods=['POST'])
@jwt_required()
def create_category():
    data = request.get_json()
    
    if not data or not data.get('name'):
        return jsonify({'message': '缺少必要的字段'}), 400
    
    if Category.query.filter_by(name=data['name']).first():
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
def update_category(category_id):
    category = Category.query.get(category_id)
    if not category:
        return jsonify({'message': '分类不存在'}), 404
    
    data = request.get_json()
    
    if data.get('name'):
        if data['name'] != category.name and Category.query.filter_by(name=data['name']).first():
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
def delete_category(category_id):
    category = Category.query.get(category_id)
    if not category:
        return jsonify({'message': '分类不存在'}), 404
    
    if category.items:
        return jsonify({'message': '该分类下存在物品，无法删除'}), 400
    
    db.session.delete(category)
    db.session.commit()
    
    return jsonify({'message': '分类删除成功'}), 200
