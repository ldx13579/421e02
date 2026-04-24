from functools import wraps
from flask import jsonify
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from app import db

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
