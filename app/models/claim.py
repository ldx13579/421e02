from app import db
from datetime import datetime

class Claim(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('lost_item.id'), nullable=False, index=True)
    claimant_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    publisher_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    status = db.Column(db.String(20), default='pending', nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    contact_info = db.Column(db.String(200), nullable=True)
    proof = db.Column(db.Text, nullable=True)
    review_comment = db.Column(db.Text, nullable=True)
    reviewed_at = db.Column(db.DateTime, nullable=True)
    is_deleted = db.Column(db.Boolean, default=False, nullable=False, index=True)
    deleted_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    item = db.relationship('LostItem', backref='claims', foreign_keys=[item_id])
    claimant = db.relationship('User', back_populates='claims', foreign_keys=[claimant_id])
    publisher = db.relationship('User', foreign_keys=[publisher_id])
    
    __table_args__ = (
        db.UniqueConstraint('item_id', 'claimant_id', name='unique_claim_per_item_user'),
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'item_id': self.item_id,
            'item_title': self.item.title if self.item else None,
            'claimant_id': self.claimant_id,
            'claimant_name': self.claimant.username if self.claimant else None,
            'claimant_credit': self.claimant.credit_score if self.claimant else None,
            'publisher_id': self.publisher_id,
            'status': self.status,
            'description': self.description,
            'contact_info': self.contact_info,
            'proof': self.proof,
            'review_comment': self.review_comment,
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
