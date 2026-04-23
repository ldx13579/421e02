from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Report, User, Claim, LostItem, REPORT_TYPES, REPORT_TARGET_TYPES
from app.utils import handle_db_operation
from app.services.credit_service import CreditService
from datetime import datetime

report_bp = Blueprint('report', __name__)

ALLOWED_REPORT_STATUSES = ['pending', 'processing', 'resolved', 'dismissed']
ALLOWED_SORT_FIELDS = ['id', 'created_at', 'updated_at', 'status']
ALLOWED_SORT_ORDERS = ['asc', 'desc']

PENALTY_SCORES = {
    'fraud_claim': -10,
    'fraud_item': -5,
    'spam': -3,
    'inappropriate_content': -5,
    'other': 0
}

@report_bp.route('', methods=['POST'])
@jwt_required()
@handle_db_operation
def submit_report():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    required_fields = ['target_type', 'target_id', 'report_type', 'description']
    if not data or not all(data.get(field) for field in required_fields):
        return jsonify({'message': '缺少必要的字段'}), 400
    
    target_type = data.get('target_type')
    target_id = data.get('target_id')
    report_type = data.get('report_type')
    
    if target_type not in REPORT_TARGET_TYPES:
        return jsonify({'message': f'无效的举报目标类型，可用类型: {REPORT_TARGET_TYPES}'}), 400
    
    if report_type not in REPORT_TYPES:
        return jsonify({'message': f'无效的举报类型，可用类型: {REPORT_TYPES}'}), 400
    
    target_user_id = None
    
    if target_type == 'claim':
        claim = Claim.query.filter_by(id=target_id, is_deleted=False).first()
        if not claim:
            return jsonify({'message': '认领申请不存在'}), 404
        target_user_id = claim.claimant_id
        
        if claim.claimant_id == user_id:
            return jsonify({'message': '不能举报自己的认领申请'}), 400
    
    elif target_type == 'item':
        item = LostItem.query.filter_by(id=target_id, is_deleted=False).first()
        if not item:
            return jsonify({'message': '物品不存在'}), 404
        target_user_id = item.publisher_id
        
        if item.publisher_id == user_id:
            return jsonify({'message': '不能举报自己发布的物品'}), 400
    
    elif target_type == 'user':
        target_user = User.query.filter_by(id=target_id, is_deleted=False).first()
        if not target_user:
            return jsonify({'message': '用户不存在'}), 404
        target_user_id = target_id
        
        if target_id == user_id:
            return jsonify({'message': '不能举报自己'}), 400
    
    existing_report = Report.query.filter_by(
        reporter_id=user_id,
        target_type=target_type,
        target_id=target_id
    ).first()
    
    if existing_report:
        return jsonify({'message': '您已提交过此举报'}), 400
    
    report = Report(
        reporter_id=user_id,
        target_type=target_type,
        target_id=target_id,
        report_type=report_type,
        description=data.get('description'),
        status='pending'
    )
    
    db.session.add(report)
    db.session.commit()
    
    return jsonify({
        'message': '举报已提交，等待审核',
        'report': report.to_dict()
    }), 201

@report_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_reports():
    user_id = int(get_jwt_identity())
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status', '')
    sort_by = request.args.get('sort_by', 'created_at')
    sort_order = request.args.get('sort_order', 'desc')
    
    if sort_by not in ALLOWED_SORT_FIELDS:
        sort_by = 'created_at'
    if sort_order not in ALLOWED_SORT_ORDERS:
        sort_order = 'desc'
    if status and status not in ALLOWED_REPORT_STATUSES:
        status = ''
    
    query = Report.query.filter_by(reporter_id=user_id)
    
    if status:
        query = query.filter_by(status=status)
    
    sort_column = getattr(Report, sort_by)
    if sort_order == 'desc':
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'reports': [r.to_dict() for r in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page
    }), 200

@report_bp.route('/<int:report_id>', methods=['GET'])
@jwt_required()
def get_report(report_id):
    user_id = int(get_jwt_identity())
    report = Report.query.filter_by(id=report_id).first()
    
    if not report:
        return jsonify({'message': '举报不存在'}), 404
    
    if report.reporter_id != user_id:
        return jsonify({'message': '无权限查看此举报'}), 403
    
    return jsonify(report.to_dict()), 200

@report_bp.route('/<int:report_id>/cancel', methods=['POST'])
@jwt_required()
@handle_db_operation
def cancel_report(report_id):
    user_id = int(get_jwt_identity())
    report = Report.query.filter_by(id=report_id).first()
    
    if not report:
        return jsonify({'message': '举报不存在'}), 404
    
    if report.reporter_id != user_id:
        return jsonify({'message': '无权限取消此举报'}), 403
    
    if report.status != 'pending':
        return jsonify({'message': '只能取消待处理的举报'}), 400
    
    db.session.delete(report)
    db.session.commit()
    
    return jsonify({'message': '举报已取消'}), 200

@report_bp.route('/types', methods=['GET'])
@jwt_required()
def get_report_types():
    return jsonify({
        'target_types': REPORT_TARGET_TYPES,
        'report_types': REPORT_TYPES,
        'penalty_scores': PENALTY_SCORES
    }), 200

@report_bp.route('/config', methods=['GET'])
@jwt_required()
def get_config():
    return jsonify({
        'target_types': REPORT_TARGET_TYPES,
        'report_types': REPORT_TYPES,
        'statuses': ALLOWED_REPORT_STATUSES,
        'penalty_scores': PENALTY_SCORES
    }), 200
