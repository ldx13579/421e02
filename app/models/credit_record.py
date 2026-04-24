from app import db
from datetime import datetime

class CreditRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    type = db.Column(db.String(50), nullable=False, index=True)
    score_change = db.Column(db.Integer, nullable=False)
    previous_score = db.Column(db.Integer, nullable=False)
    new_score = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(200), nullable=False)
    related_type = db.Column(db.String(50), nullable=True)
    related_id = db.Column(db.Integer, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'type': self.type,
            'score_change': self.score_change,
            'previous_score': self.previous_score,
            'new_score': self.new_score,
            'description': self.description,
            'related_type': self.related_type,
            'related_id': self.related_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

CREDIT_CONFIG = {
    'complete_claim': {'score': 5, 'desc': '成功完成认领'},
    'publish_item': {'score': 2, 'desc': '发布招领信息'},
    'cancel_claim': {'score': -2, 'desc': '取消认领申请'},
    'fraud_claim': {'score': -10, 'desc': '虚假认领'},
    'report_item': {'score': -5, 'desc': '发布虚假信息'},
    'successful_pickup': {'score': 3, 'desc': '成功交接物品'},
}
