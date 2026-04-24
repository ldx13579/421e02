from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import LostItem, Category
from datetime import datetime
from sqlalchemy import or_
from app.utils import handle_db_operation

lost_item_bp = Blueprint('lost_item', __name__)

ALLOWED_SORT_FIELDS = ['id', 'title', 'created_at', 'updated_at', 'status']
ALLOWED_SORT_ORDERS = ['asc', 'desc']
ALLOWED_ITEM_TYPES = ['lost', 'found']
ALLOWED_STATUSES = ['active', 'offline']

@lost_item_bp.route('', methods=['GET'])
def get_items():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    keyword = request.args.get('keyword', '')
    category_id = request.args.get('category_id', type=int)
    item_type = request.args.get('item_type', '')
    sort_by = request.args.get('sort_by', 'created_at')
    sort_order = request.args.get('sort_order', 'desc')
    
    if sort_by not in ALLOWED_SORT_FIELDS:
        sort_by = 'created_at'
    if sort_order not in ALLOWED_SORT_ORDERS:
        sort_order = 'desc'
    if item_type and item_type not in ALLOWED_ITEM_TYPES:
        item_type = ''
    
    query = LostItem.query.filter_by(status='active', is_deleted=False)
    
    if keyword:
        query = query.filter(
            or_(
                LostItem.title.contains(keyword),
                LostItem.description.contains(keyword),
                LostItem.location.contains(keyword)
            )
        )
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    if item_type:
        query = query.filter_by(item_type=item_type)
    
    sort_column = getattr(LostItem, sort_by)
    if sort_order == 'desc':
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    items = [item.to_dict() for item in pagination.items]
    
    return jsonify({
        'items': items,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page
    }), 200

@lost_item_bp.route('/<int:item_id>', methods=['GET'])
def get_item(item_id):
    item = LostItem.query.filter_by(id=item_id, is_deleted=False).first()
    if not item:
        return jsonify({'message': '物品不存在'}), 404
    return jsonify(item.to_dict()), 200

@lost_item_bp.route('', methods=['POST'])
@jwt_required()
@handle_db_operation
def create_item():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    required_fields = ['title', 'description', 'item_type', 'category_id']
    if not all(data.get(field) for field in required_fields):
        return jsonify({'message': '缺少必要的字段'}), 400
    
    category = Category.query.filter_by(id=data['category_id'], is_deleted=False).first()
    if not category:
        return jsonify({'message': '分类不存在'}), 400
    
    item_type = data['item_type']
    if item_type not in ALLOWED_ITEM_TYPES:
        return jsonify({'message': '物品类型必须是 lost 或 found'}), 400
    
    item = LostItem(
        title=data['title'],
        description=data['description'],
        item_type=item_type,
        category_id=data['category_id'],
        publisher_id=user_id,
        location=data.get('location'),
        contact_info=data.get('contact_info'),
        image_url=data.get('image_url')
    )
    
    db.session.add(item)
    db.session.commit()
    
    return jsonify({
        'message': '发布成功',
        'item': item.to_dict()
    }), 201

@lost_item_bp.route('/<int:item_id>', methods=['PUT'])
@jwt_required()
@handle_db_operation
def update_item(item_id):
    user_id = int(get_jwt_identity())
    item = LostItem.query.filter_by(id=item_id, is_deleted=False).first()
    
    if not item:
        return jsonify({'message': '物品不存在'}), 404
    
    if item.publisher_id != user_id:
        return jsonify({'message': '无权限修改此物品'}), 403
    
    data = request.get_json()
    
    if data.get('title'):
        item.title = data['title']
    if data.get('description'):
        item.description = data['description']
    if data.get('category_id'):
        category = Category.query.filter_by(id=data['category_id'], is_deleted=False).first()
        if not category:
            return jsonify({'message': '分类不存在'}), 400
        item.category_id = data['category_id']
    if 'location' in data:
        item.location = data['location']
    if 'contact_info' in data:
        item.contact_info = data['contact_info']
    if 'image_url' in data:
        item.image_url = data['image_url']
    
    db.session.commit()
    
    return jsonify({
        'message': '更新成功',
        'item': item.to_dict()
    }), 200

@lost_item_bp.route('/<int:item_id>/offline', methods=['POST'])
@jwt_required()
@handle_db_operation
def offline_item(item_id):
    user_id = int(get_jwt_identity())
    item = LostItem.query.filter_by(id=item_id, is_deleted=False).first()
    
    if not item:
        return jsonify({'message': '物品不存在'}), 404
    
    if item.publisher_id != user_id:
        return jsonify({'message': '无权限操作此物品'}), 403
    
    if item.status == 'offline':
        return jsonify({'message': '物品已下架'}), 400
    
    item.status = 'offline'
    db.session.commit()
    
    return jsonify({'message': '下架成功'}), 200

@lost_item_bp.route('/<int:item_id>/online', methods=['POST'])
@jwt_required()
@handle_db_operation
def online_item(item_id):
    user_id = int(get_jwt_identity())
    item = LostItem.query.filter_by(id=item_id, is_deleted=False).first()
    
    if not item:
        return jsonify({'message': '物品不存在'}), 404
    
    if item.publisher_id != user_id:
        return jsonify({'message': '无权限操作此物品'}), 403
    
    if item.status == 'active':
        return jsonify({'message': '物品已上架'}), 400
    
    item.status = 'active'
    db.session.commit()
    
    return jsonify({'message': '上架成功'}), 200

@lost_item_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_items():
    user_id = int(get_jwt_identity())
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status', '')
    sort_by = request.args.get('sort_by', 'created_at')
    sort_order = request.args.get('sort_order', 'desc')
    
    if sort_by not in ALLOWED_SORT_FIELDS:
        sort_by = 'created_at'
    if sort_order not in ALLOWED_SORT_ORDERS:
        sort_order = 'desc'
    if status and status not in ALLOWED_STATUSES:
        status = ''
    
    query = LostItem.query.filter_by(publisher_id=user_id, is_deleted=False)
    
    if status:
        query = query.filter_by(status=status)
    
    sort_column = getattr(LostItem, sort_by)
    if sort_order == 'desc':
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    items = [item.to_dict() for item in pagination.items]
    
    return jsonify({
        'items': items,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page
    }), 200

@lost_item_bp.route('/<int:item_id>', methods=['DELETE'])
@jwt_required()
@handle_db_operation
def delete_item(item_id):
    user_id = int(get_jwt_identity())
    item = LostItem.query.filter_by(id=item_id, is_deleted=False).first()
    
    if not item:
        return jsonify({'message': '物品不存在'}), 404
    
    if item.publisher_id != user_id:
        return jsonify({'message': '无权限删除此物品'}), 403
    
    item.is_deleted = True
    item.deleted_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'message': 'Item deleted (soft delete)'}), 200
