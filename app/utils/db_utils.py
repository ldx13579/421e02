from functools import wraps
from flask import jsonify
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from app import db
from datetime import datetime, timedelta
from app.models import Like, Favorite, Claim

RATE_LIMIT_CONFIG = {
    'like_toggle_per_item': {
        'max_operations': 3,
        'window_minutes': 1,
        'min_interval_seconds': 3
    },
    'like_per_minute': {
        'max_operations': 20,
        'window_minutes': 1
    },
    'favorite_toggle_per_item': {
        'max_operations': 3,
        'window_minutes': 1,
        'min_interval_seconds': 3
    },
    'favorite_per_minute': {
        'max_operations': 15,
        'window_minutes': 1
    },
    'claim_submit': {
        'max_operations': 5,
        'window_minutes': 1
    }
}

def handle_db_operation(operation_func):
    @wraps(operation_func)
    def wrapper(*args, **kwargs):
        try:
            return operation_func(*args, **kwargs)
        except IntegrityError as e:
            db.session.rollback()
            error_msg = str(e.orig) if e.orig else '数据完整性错误'
            return jsonify({'message': f'操作失败: {error_msg}'}), 400
        except SQLAlchemyError as e:
            db.session.rollback()
            return jsonify({'message': f'数据库操作失败: {str(e)}'}), 500
        except Exception as e:
            db.session.rollback()
            return jsonify({'message': f'操作失败: {str(e)}'}), 500
    return wrapper

def validate_sort_field(sort_by, allowed_fields):
    if sort_by not in allowed_fields:
        return allowed_fields[0]
    return sort_by

def validate_sort_order(sort_order):
    if sort_order not in ['asc', 'desc']:
        return 'desc'
    return sort_order

def check_like_rate_limit(user_id, item_id=None):
    now = datetime.utcnow()
    config = RATE_LIMIT_CONFIG['like_toggle_per_item']
    global_config = RATE_LIMIT_CONFIG['like_per_minute']
    
    if item_id:
        window_start = now - timedelta(minutes=config['window_minutes'])
        recent_likes = Like.query.filter(
            Like.user_id == user_id,
            Like.item_id == item_id,
            Like.created_at >= window_start
        ).count()
        
        if recent_likes >= config['max_operations']:
            return False, f'操作过于频繁，请等待 {config["window_minutes"]} 分钟后再试'
    
    global_window_start = now - timedelta(minutes=global_config['window_minutes'])
    recent_global_likes = Like.query.filter(
        Like.user_id == user_id,
        Like.created_at >= global_window_start
    ).count()
    
    if recent_global_likes >= global_config['max_operations']:
        return False, f'操作过于频繁，请等待后再试'
    
    return True, None

def check_favorite_rate_limit(user_id, item_id=None):
    now = datetime.utcnow()
    config = RATE_LIMIT_CONFIG['favorite_toggle_per_item']
    global_config = RATE_LIMIT_CONFIG['favorite_per_minute']
    
    if item_id:
        window_start = now - timedelta(minutes=config['window_minutes'])
        recent_favorites = Favorite.query.filter(
            Favorite.user_id == user_id,
            Favorite.item_id == item_id,
            Favorite.created_at >= window_start
        ).count()
        
        if recent_favorites >= config['max_operations']:
            return False, f'操作过于频繁，请等待 {config["window_minutes"]} 分钟后再试'
    
    global_window_start = now - timedelta(minutes=global_config['window_minutes'])
    recent_global_favorites = Favorite.query.filter(
        Favorite.user_id == user_id,
        Favorite.created_at >= global_window_start
    ).count()
    
    if recent_global_favorites >= global_config['max_operations']:
        return False, f'操作过于频繁，请等待后再试'
    
    return True, None

def check_claim_rate_limit(user_id):
    now = datetime.utcnow()
    config = RATE_LIMIT_CONFIG['claim_submit']
    
    window_start = now - timedelta(minutes=config['window_minutes'])
    recent_claims = Claim.query.filter(
        Claim.claimant_id == user_id,
        Claim.created_at >= window_start
    ).count()
    
    if recent_claims >= config['max_operations']:
        return False, f'提交过于频繁，每分钟最多提交 {config["max_operations"]} 次认领申请'
    
    return True, None
