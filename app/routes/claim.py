from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Claim, LostItem, User
from app.utils import handle_db_operation
from app.services.message_service import MessageService
from app.services.credit_service import CreditService
from datetime import datetime

claim_bp = Blueprint('claim', __name__)

ALLOWED_CLAIM_STATUSES = ['pending', 'approved', 'rejected']
ALLOWED_SORT_FIELDS = ['id', 'created_at', 'updated_at', 'status']
ALLOWED_SORT_ORDERS = ['asc', 'desc']

@claim_bp.route('', methods=['POST'])
@jwt_required()
@handle_db_operation
def submit_claim():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or not data.get('item_id'):
        return jsonify({'message': '缺少必要的字段'}), 400
    
    item_id = data['item_id']
    item = LostItem.query.filter_by(id=item_id, is_deleted=False, status='active').first()
    
    if not item:
        return jsonify({'message': '物品不存在或已下架'}), 404
    
    if item.publisher_id == user_id:
        return jsonify({'message': '不能认领自己发布的物品'}), 400
    
    existing_claim = Claim.query.filter_by(
        item_id=item_id,
        claimant_id=user_id,
        is_deleted=False
    ).first()
    
    if existing_claim:
        return jsonify({'message': '您已提交过认领申请'}), 400
    
    pending_claims = Claim.query.filter_by(
        item_id=item_id,
        status='pending',
        is_deleted=False
    ).count()
    
    claim = Claim(
        item_id=item_id,
        claimant_id=user_id,
        publisher_id=item.publisher_id,
        status='pending',
        description=data.get('description'),
        contact_info=data.get('contact_info'),
        proof=data.get('proof')
    )
    
    db.session.add(claim)
    db.session.commit()
    
    claimant = User.query.get(user_id)
    MessageService.notify_claim_submitted(
        publisher_id=item.publisher_id,
        item_title=item.title,
        claimant_name=claimant.username if claimant else '未知用户',
        claim_id=claim.id
    )
    
    return jsonify({
        'message': '认领申请提交成功',
        'claim': claim.to_dict(),
        'pending_claims_count': pending_claims + 1
    }), 201

@claim_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_claims():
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
    if status and status not in ALLOWED_CLAIM_STATUSES:
        status = ''
    
    query = Claim.query.filter_by(claimant_id=user_id, is_deleted=False)
    
    if status:
        query = query.filter_by(status=status)
    
    sort_column = getattr(Claim, sort_by)
    if sort_order == 'desc':
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'claims': [claim.to_dict() for claim in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page
    }), 200

@claim_bp.route('/received', methods=['GET'])
@jwt_required()
def get_received_claims():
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
    if status and status not in ALLOWED_CLAIM_STATUSES:
        status = ''
    
    query = Claim.query.filter_by(publisher_id=user_id, is_deleted=False)
    
    if status:
        query = query.filter_by(status=status)
    
    sort_column = getattr(Claim, sort_by)
    if sort_order == 'desc':
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'claims': [claim.to_dict() for claim in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page
    }), 200

@claim_bp.route('/<int:claim_id>', methods=['GET'])
@jwt_required()
def get_claim(claim_id):
    user_id = int(get_jwt_identity())
    claim = Claim.query.filter_by(id=claim_id, is_deleted=False).first()
    
    if not claim:
        return jsonify({'message': '认领申请不存在'}), 404
    
    if claim.claimant_id != user_id and claim.publisher_id != user_id:
        return jsonify({'message': '无权限查看此认领申请'}), 403
    
    return jsonify(claim.to_dict()), 200

@claim_bp.route('/<int:claim_id>/approve', methods=['POST'])
@jwt_required()
@handle_db_operation
def approve_claim(claim_id):
    user_id = int(get_jwt_identity())
    claim = Claim.query.filter_by(id=claim_id, is_deleted=False).first()
    
    if not claim:
        return jsonify({'message': '认领申请不存在'}), 404
    
    if claim.publisher_id != user_id:
        return jsonify({'message': '无权限审核此认领申请'}), 403
    
    if claim.status != 'pending':
        return jsonify({'message': '只能审核待处理的认领申请'}), 400
    
    claim.status = 'approved'
    claim.reviewed_at = datetime.utcnow()
    
    item = LostItem.query.get(claim.item_id)
    if item:
        item.status = 'offline'
    
    db.session.commit()
    
    publisher = User.query.get(user_id)
    claimant = User.query.get(claim.claimant_id)
    
    MessageService.notify_claim_approved(
        claimant_id=claim.claimant_id,
        item_title=item.title if item else '物品',
        publisher_name=publisher.username if publisher else '未知用户',
        claim_id=claim.id
    )
    
    if claimant:
        CreditService.update_credit_score(claimant, 'complete_claim', 'claim', claim.id)
    
    return jsonify({
        'message': '认领申请已通过',
        'claim': claim.to_dict()
    }), 200

@claim_bp.route('/<int:claim_id>/reject', methods=['POST'])
@jwt_required()
@handle_db_operation
def reject_claim(claim_id):
    user_id = int(get_jwt_identity())
    claim = Claim.query.filter_by(id=claim_id, is_deleted=False).first()
    
    if not claim:
        return jsonify({'message': '认领申请不存在'}), 404
    
    if claim.publisher_id != user_id:
        return jsonify({'message': '无权限审核此认领申请'}), 403
    
    if claim.status != 'pending':
        return jsonify({'message': '只能审核待处理的认领申请'}), 400
    
    data = request.get_json() or {}
    reject_reason = data.get('reason', '')
    
    claim.status = 'rejected'
    claim.review_comment = reject_reason
    claim.reviewed_at = datetime.utcnow()
    
    db.session.commit()
    
    publisher = User.query.get(user_id)
    item = LostItem.query.get(claim.item_id)
    
    MessageService.notify_claim_rejected(
        claimant_id=claim.claimant_id,
        item_title=item.title if item else '物品',
        publisher_name=publisher.username if publisher else '未知用户',
        reject_reason=reject_reason,
        claim_id=claim.id
    )
    
    return jsonify({
        'message': '认领申请已拒绝',
        'claim': claim.to_dict()
    }), 200

@claim_bp.route('/<int:claim_id>/cancel', methods=['POST'])
@jwt_required()
@handle_db_operation
def cancel_claim(claim_id):
    user_id = int(get_jwt_identity())
    claim = Claim.query.filter_by(id=claim_id, is_deleted=False).first()
    
    if not claim:
        return jsonify({'message': '认领申请不存在'}), 404
    
    if claim.claimant_id != user_id:
        return jsonify({'message': '无权限取消此认领申请'}), 403
    
    if claim.status != 'pending':
        return jsonify({'message': '只能取消待处理的认领申请'}), 400
    
    claim.is_deleted = True
    claim.deleted_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({'message': '认领申请已取消'}), 200

@claim_bp.route('/item/<int:item_id>', methods=['GET'])
@jwt_required()
def get_item_claims(item_id):
    user_id = int(get_jwt_identity())
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status', '')
    sort_by = request.args.get('sort_by', 'created_at')
    sort_order = request.args.get('sort_order', 'desc')
    
    item = LostItem.query.filter_by(id=item_id, is_deleted=False).first()
    
    if not item:
        return jsonify({'message': '物品不存在'}), 404
    
    if item.publisher_id != user_id:
        return jsonify({'message': '无权限查看此物品的认领申请'}), 403
    
    if sort_by not in ALLOWED_SORT_FIELDS:
        sort_by = 'created_at'
    if sort_order not in ALLOWED_SORT_ORDERS:
        sort_order = 'desc'
    if status and status not in ALLOWED_CLAIM_STATUSES:
        status = ''
    
    query = Claim.query.filter_by(item_id=item_id, is_deleted=False)
    
    if status:
        query = query.filter_by(status=status)
    
    sort_column = getattr(Claim, sort_by)
    if sort_order == 'desc':
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'claims': [claim.to_dict() for claim in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page
    }), 200
