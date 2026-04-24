from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Like, Favorite, LostItem, User
from app.utils import handle_db_operation, check_like_rate_limit, check_favorite_rate_limit
from app.services.message_service import MessageService
from sqlalchemy import func

like_bp = Blueprint('like', __name__)
favorite_bp = Blueprint('favorite', __name__)

ALLOWED_SORT_FIELDS = ['id', 'created_at']
ALLOWED_SORT_ORDERS = ['asc', 'desc']

@like_bp.route('/toggle/<int:item_id>', methods=['POST'])
@jwt_required()
@handle_db_operation
def toggle_like(item_id):
    user_id = int(get_jwt_identity())
    
    rate_ok, rate_msg = check_like_rate_limit(user_id, item_id)
    if not rate_ok:
        return jsonify({'message': rate_msg}), 429
    
    item = LostItem.query.filter_by(id=item_id, is_deleted=False).first()
    if not item:
        return jsonify({'message': '物品不存在'}), 404
    
    existing_like = Like.query.filter_by(user_id=user_id, item_id=item_id).first()
    
    if existing_like:
        db.session.delete(existing_like)
        db.session.commit()
        return jsonify({
            'message': '已取消点赞',
            'is_liked': False,
            'like_count': Like.query.filter_by(item_id=item_id).count()
        }), 200
    else:
        like = Like(user_id=user_id, item_id=item_id)
        db.session.add(like)
        db.session.commit()
        
        if item.publisher_id != user_id:
            liker = User.query.get(user_id)
            MessageService.notify_item_liked(
                item_id=item_id,
                item_title=item.title,
                publisher_id=item.publisher_id,
                liker_name=liker.username if liker else '未知用户'
            )
        
        return jsonify({
            'message': '点赞成功',
            'is_liked': True,
            'like_count': Like.query.filter_by(item_id=item_id).count()
        }), 201

@like_bp.route('/item/<int:item_id>', methods=['GET'])
@jwt_required()
def check_like_status(item_id):
    user_id = int(get_jwt_identity())
    
    is_liked = Like.query.filter_by(user_id=user_id, item_id=item_id).first() is not None
    like_count = Like.query.filter_by(item_id=item_id).count()
    
    return jsonify({
        'is_liked': is_liked,
        'like_count': like_count
    }), 200

@like_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_likes():
    user_id = int(get_jwt_identity())
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    sort_by = request.args.get('sort_by', 'created_at')
    sort_order = request.args.get('sort_order', 'desc')
    
    if sort_by not in ALLOWED_SORT_FIELDS:
        sort_by = 'created_at'
    if sort_order not in ALLOWED_SORT_ORDERS:
        sort_order = 'desc'
    
    query = Like.query.filter_by(user_id=user_id)
    
    sort_column = getattr(Like, sort_by)
    if sort_order == 'desc':
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    items_with_like = []
    for like in pagination.items:
        item = LostItem.query.filter_by(id=like.item_id, is_deleted=False).first()
        if item:
            items_with_like.append({
                'like_id': like.id,
                'liked_at': like.created_at.isoformat() if like.created_at else None,
                'item': item.to_dict()
            })
    
    return jsonify({
        'items': items_with_like,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page
    }), 200

@favorite_bp.route('/toggle/<int:item_id>', methods=['POST'])
@jwt_required()
@handle_db_operation
def toggle_favorite(item_id):
    user_id = int(get_jwt_identity())
    
    rate_ok, rate_msg = check_favorite_rate_limit(user_id, item_id)
    if not rate_ok:
        return jsonify({'message': rate_msg}), 429
    
    item = LostItem.query.filter_by(id=item_id, is_deleted=False).first()
    if not item:
        return jsonify({'message': '物品不存在'}), 404
    
    existing_favorite = Favorite.query.filter_by(user_id=user_id, item_id=item_id).first()
    
    if existing_favorite:
        db.session.delete(existing_favorite)
        db.session.commit()
        return jsonify({
            'message': '已取消收藏',
            'is_favorited': False,
            'favorite_count': Favorite.query.filter_by(item_id=item_id).count()
        }), 200
    else:
        favorite = Favorite(user_id=user_id, item_id=item_id)
        db.session.add(favorite)
        db.session.commit()
        
        return jsonify({
            'message': '收藏成功',
            'is_favorited': True,
            'favorite_count': Favorite.query.filter_by(item_id=item_id).count()
        }), 201

@favorite_bp.route('/item/<int:item_id>', methods=['GET'])
@jwt_required()
def check_favorite_status(item_id):
    user_id = int(get_jwt_identity())
    
    is_favorited = Favorite.query.filter_by(user_id=user_id, item_id=item_id).first() is not None
    favorite_count = Favorite.query.filter_by(item_id=item_id).count()
    
    return jsonify({
        'is_favorited': is_favorited,
        'favorite_count': favorite_count
    }), 200

@favorite_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_favorites():
    user_id = int(get_jwt_identity())
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    sort_by = request.args.get('sort_by', 'created_at')
    sort_order = request.args.get('sort_order', 'desc')
    
    if sort_by not in ALLOWED_SORT_FIELDS:
        sort_by = 'created_at'
    if sort_order not in ALLOWED_SORT_ORDERS:
        sort_order = 'desc'
    
    query = Favorite.query.filter_by(user_id=user_id)
    
    sort_column = getattr(Favorite, sort_by)
    if sort_order == 'desc':
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    items_with_favorite = []
    for favorite in pagination.items:
        item = LostItem.query.filter_by(id=favorite.item_id, is_deleted=False).first()
        if item:
            items_with_favorite.append({
                'favorite_id': favorite.id,
                'favorited_at': favorite.created_at.isoformat() if favorite.created_at else None,
                'item': item.to_dict()
            })
    
    return jsonify({
        'items': items_with_favorite,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page
    }), 200
