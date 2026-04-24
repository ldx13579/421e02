from app import db
from datetime import datetime

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(50), nullable=False, index=True)
    is_read = db.Column(db.Boolean, default=False, nullable=False, index=True)
    is_pushed = db.Column(db.Boolean, default=False, nullable=False, index=True)
    pushed_at = db.Column(db.DateTime, nullable=True)
    related_type = db.Column(db.String(50), nullable=True)
    related_id = db.Column(db.Integer, nullable=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    sender = db.relationship('User', foreign_keys=[sender_id])
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'content': self.content,
            'type': self.type,
            'is_read': self.is_read,
            'is_pushed': self.is_pushed,
            'pushed_at': self.pushed_at.isoformat() if self.pushed_at else None,
            'related_type': self.related_type,
            'related_id': self.related_id,
            'sender_id': self.sender_id,
            'sender_name': self.sender.username if self.sender else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
