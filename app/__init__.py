from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from config import Config

db = SQLAlchemy()
jwt = JWTManager()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    jwt.init_app(app)
    
    from app.routes.auth import auth_bp
    from app.routes.category import category_bp
    from app.routes.lost_item import lost_item_bp
    from app.routes.claim import claim_bp
    from app.routes.message import message_bp
    from app.routes.like_favorite import like_bp, favorite_bp
    from app.routes.credit import credit_bp
    from app.routes.report import report_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(category_bp, url_prefix='/api/categories')
    app.register_blueprint(lost_item_bp, url_prefix='/api/items')
    app.register_blueprint(claim_bp, url_prefix='/api/claims')
    app.register_blueprint(message_bp, url_prefix='/api/messages')
    app.register_blueprint(like_bp, url_prefix='/api/likes')
    app.register_blueprint(favorite_bp, url_prefix='/api/favorites')
    app.register_blueprint(credit_bp, url_prefix='/api/credit')
    app.register_blueprint(report_bp, url_prefix='/api/reports')
    
    with app.app_context():
        db.create_all()
    
    return app
