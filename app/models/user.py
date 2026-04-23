from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from datetime import datetime

DEFAULT_CREDIT_SCORE = 100

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    credit_score = db.Column(db.Integer, default=DEFAULT_CREDIT_SCORE, nullable=False)
    is_deleted = db.Column(db.Boolean, default=False, nullable=False, index=True)
    deleted_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('LostItem', backref='publisher', lazy=True)
    claims = db.relationship('Claim', back_populates='claimant', lazy=True, foreign_keys='Claim.claimant_id')
    messages = db.relationship('Message', backref='user', lazy=True, foreign_keys='Message.user_id')
    likes = db.relationship('Like', backref='user', lazy=True)
    favorites = db.relationship('Favorite', backref='user', lazy=True)
    credit_records = db.relationship('CreditRecord', backref='user', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'credit_score': self.credit_score,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def to_public_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'credit_score': self.credit_score
        }
