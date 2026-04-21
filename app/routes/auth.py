from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import db
from app.models import User
from app.utils import handle_db_operation
from sqlalchemy.exc import SQLAlchemyError

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
@handle_db_operation
def register():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({'message': '缺少必要的字段'}), 400
    
    if User.query.filter_by(username=data['username'], is_deleted=False).first():
        return jsonify({'message': '用户名已存在'}), 400
    
    if User.query.filter_by(email=data['email'], is_deleted=False).first():
        return jsonify({'message': '邮箱已注册'}), 400
    
    user = User(
        username=data['username'],
        email=data['email']
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'message': '注册成功',
        'user': user.to_dict()
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'message': '缺少必要的字段'}), 400
    
    user = User.query.filter_by(username=data['username'], is_deleted=False).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'message': '用户名或密码错误'}), 401
    
    access_token = create_access_token(identity=str(user.id))
    
    return jsonify({
        'message': '登录成功',
        'access_token': access_token,
        'user': user.to_dict()
    }), 200

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = int(get_jwt_identity())
    user = User.query.filter_by(id=user_id, is_deleted=False).first()
    
    if not user:
        return jsonify({'message': '用户不存在'}), 404
    
    return jsonify(user.to_dict()), 200

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
@handle_db_operation
def update_profile():
    user_id = int(get_jwt_identity())
    user = User.query.filter_by(id=user_id, is_deleted=False).first()
    
    if not user:
        return jsonify({'message': '用户不存在'}), 404
    
    data = request.get_json()
    
    if data.get('email'):
        if data['email'] != user.email and User.query.filter_by(email=data['email'], is_deleted=False).first():
            return jsonify({'message': '邮箱已被使用'}), 400
        user.email = data['email']
    
    if data.get('password'):
        user.set_password(data['password'])
    
    db.session.commit()
    
    return jsonify({
        'message': '更新成功',
        'user': user.to_dict()
    }), 200

@auth_bp.route('/profile', methods=['DELETE'])
@jwt_required()
@handle_db_operation
def delete_profile():
    from datetime import datetime
    user_id = int(get_jwt_identity())
    user = User.query.filter_by(id=user_id, is_deleted=False).first()
    
    if not user:
        return jsonify({'message': '用户不存在'}), 404
    
    user.is_deleted = True
    user.deleted_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'message': '账户已注销（逻辑删除）'}), 200
