from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Message
from app.utils import handle_db_operation
from datetime import datetime

message_bp = Blueprint('message', __name__)

ALLOWED_MESSAGE_TYPES = ['claim_submitted', 'claim_approved', 'claim_rejected', 'item_liked', 'credit_changed', 'item_status_changed', 'system']
ALLOWED_SORT_FIELDS = ['id', 'created_at']
ALLOWED_SORT_ORDERS = ['asc', 'desc']

@message_bp.route('', methods=['GET'])
@jwt_required()
def get_messages():
    user_id = int(get_jwt_identity())
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    is_read = request.args.get('is_read', type=lambda x: x.lower() == 'true' if x else None)
    msg_type = request.args.get('type', '')
    sort_by = request.args.get('sort_by', 'created_at')
    sort_order = request.args.get('sort_order', 'desc')
    
    if sort_by not in ALLOWED_SORT_FIELDS:
        sort_by = 'created_at'
    if sort_order not in ALLOWED_SORT_ORDERS:
        sort_order = 'desc'
    if msg_type and msg_type not in ALLOWED_MESSAGE_TYPES:
        msg_type = ''
    
    query = Message.query.filter_by(user_id=user_id)
    
    if is_read is not None:
        query = query.filter_by(is_read=is_read)
    
    if msg_type:
        query = query.filter_by(type=msg_type)
    
    sort_column = getattr(Message, sort_by)
    if sort_order == 'desc':
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    unread_count = Message.query.filter_by(user_id=user_id, is_read=False).count()
    
    return jsonify({
        'messages': [msg.to_dict() for msg in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page,
        'unread_count': unread_count
    }), 200

@message_bp.route('/unread/count', methods=['GET'])
@jwt_required()
def get_unread_count():
    user_id = int(get_jwt_identity())
    count = Message.query.filter_by(user_id=user_id, is_read=False).count()
    return jsonify({'unread_count': count}), 200

@message_bp.route('/<int:message_id>', methods=['GET'])
@jwt_required()
def get_message(message_id):
    user_id = int(get_jwt_identity())
    message = Message.query.filter_by(id=message_id, user_id=user_id).first()
    
    if not message:
        return jsonify({'message': '消息不存在'}), 404
    
    if not message.is_read:
        message.is_read = True
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
    
    return jsonify(message.to_dict()), 200

@message_bp.route('/<int:message_id>/read', methods=['POST'])
@jwt_required()
@handle_db_operation
def mark_as_read(message_id):
    user_id = int(get_jwt_identity())
    message = Message.query.filter_by(id=message_id, user_id=user_id).first()
    
    if not message:
        return jsonify({'message': '消息不存在'}), 404
    
    if message.is_read:
        return jsonify({'message': '消息已读'}), 400
    
    message.is_read = True
    db.session.commit()
    
    return jsonify({'message': '已标记为已读'}), 200

@message_bp.route('/read/all', methods=['POST'])
@jwt_required()
@handle_db_operation
def mark_all_as_read():
    user_id = int(get_jwt_identity())
    
    unread_messages = Message.query.filter_by(user_id=user_id, is_read=False).all()
    
    for msg in unread_messages:
        msg.is_read = True
    
    db.session.commit()
    
    return jsonify({
        'message': '所有消息已标记为已读',
        'marked_count': len(unread_messages)
    }), 200

@message_bp.route('/<int:message_id>', methods=['DELETE'])
@jwt_required()
@handle_db_operation
def delete_message(message_id):
    user_id = int(get_jwt_identity())
    message = Message.query.filter_by(id=message_id, user_id=user_id).first()
    
    if not message:
        return jsonify({'message': '消息不存在'}), 404
    
    db.session.delete(message)
    db.session.commit()
    
    return jsonify({'message': '消息已删除'}), 200

@message_bp.route('/read/selected', methods=['POST'])
@jwt_required()
@handle_db_operation
def mark_selected_as_read():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or not data.get('message_ids'):
        return jsonify({'message': '缺少消息ID列表'}), 400
    
    message_ids = data.get('message_ids', [])
    
    if not isinstance(message_ids, list):
        return jsonify({'message': '消息ID必须是数组'}), 400
    
    messages = Message.query.filter(
        Message.id.in_(message_ids),
        Message.user_id == user_id,
        Message.is_read == False
    ).all()
    
    for msg in messages:
        msg.is_read = True
    
    db.session.commit()
    
    return jsonify({
        'message': '已标记为已读',
        'marked_count': len(messages)
    }), 200
