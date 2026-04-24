from app import db
from datetime import datetime

class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    reporter_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    target_type = db.Column(db.String(50), nullable=False, index=True)
    target_id = db.Column(db.Integer, nullable=False, index=True)
    report_type = db.Column(db.String(50), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='pending', nullable=False, index=True)
    admin_comment = db.Column(db.Text, nullable=True)
    handled_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    handled_at = db.Column(db.DateTime, nullable=True)
    penalty_score = db.Column(db.Integer, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    reporter = db.relationship('User', foreign_keys=[reporter_id])
    admin = db.relationship('User', foreign_keys=[handled_by])
    
    def to_dict(self):
        return {
            'id': self.id,
            'reporter_id': self.reporter_id,
            'reporter_name': self.reporter.username if self.reporter else None,
            'target_type': self.target_type,
            'target_id': self.target_id,
            'report_type': self.report_type,
            'description': self.description,
            'status': self.status,
            'admin_comment': self.admin_comment,
            'handled_by': self.handled_by,
            'handled_at': self.handled_at.isoformat() if self.handled_at else None,
            'penalty_score': self.penalty_score,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

REPORT_TYPES = [
    'fraud_claim',
    'fraud_item',
    'spam',
    'inappropriate_content',
    'other'
]

REPORT_TARGET_TYPES = [
    'claim',
    'item',
    'user',
    'message'
]
