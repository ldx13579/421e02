from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import User, CreditRecord, CREDIT_CONFIG
from app.services.credit_service import CreditService

credit_bp = Blueprint('credit', __name__)

ALLOWED_SORT_FIELDS = ['id', 'created_at']
ALLOWED_SORT_ORDERS = ['asc', 'desc']

@credit_bp.route('/score', methods=['GET'])
@jwt_required()
def get_my_credit_score():
    user_id = int(get_jwt_identity())
    user = User.query.filter_by(id=user_id, is_deleted=False).first()
    
    if not user:
        return jsonify({'message': '用户不存在'}), 404
    
    return jsonify({
        'user_id': user.id,
        'credit_score': user.credit_score,
        'max_score': 1000,
        'min_score': 0
    }), 200

@credit_bp.route('/records', methods=['GET'])
@jwt_required()
def get_my_credit_records():
    user_id = int(get_jwt_identity())
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    sort_by = request.args.get('sort_by', 'created_at')
    sort_order = request.args.get('sort_order', 'desc')
    
    if sort_by not in ALLOWED_SORT_FIELDS:
        sort_by = 'created_at'
    if sort_order not in ALLOWED_SORT_ORDERS:
        sort_order = 'desc'
    
    query = CreditRecord.query.filter_by(user_id=user_id)
    
    sort_column = getattr(CreditRecord, sort_by)
    if sort_order == 'desc':
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    user = User.query.filter_by(id=user_id, is_deleted=False).first()
    
    return jsonify({
        'current_score': user.credit_score if user else 0,
        'records': [record.to_dict() for record in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page
    }), 200

@credit_bp.route('/config', methods=['GET'])
@jwt_required()
def get_credit_config():
    config_list = []
    for key, value in CREDIT_CONFIG.items():
        config_list.append({
            'type': key,
            'score_change': value['score'],
            'description': value['desc']
        })
    
    return jsonify({
        'configs': config_list,
        'default_score': 100,
        'max_score': 1000,
        'min_score': 0
    }), 200

@credit_bp.route('/user/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user_credit_info(user_id):
    user = User.query.filter_by(id=user_id, is_deleted=False).first()
    
    if not user:
        return jsonify({'message': '用户不存在'}), 404
    
    return jsonify({
        'user_id': user.id,
        'username': user.username,
        'credit_score': user.credit_score
    }), 200
