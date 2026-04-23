from app import db
from app.models import CreditRecord, CREDIT_CONFIG
from app.services.message_service import MessageService
from datetime import datetime

class CreditService:
    
    @staticmethod
    def update_credit_score(user, change_type, related_type=None, related_id=None, custom_score=None, custom_desc=None):
        if custom_score is not None:
            score_change = custom_score
            description = custom_desc or '信用分调整'
        else:
            config = CREDIT_CONFIG.get(change_type)
            if not config:
                return None
            score_change = config['score']
            description = config['desc']
        
        previous_score = user.credit_score
        new_score = max(0, min(1000, previous_score + score_change))
        
        user.credit_score = new_score
        
        credit_record = CreditRecord(
            user_id=user.id,
            type=change_type,
            score_change=score_change,
            previous_score=previous_score,
            new_score=new_score,
            description=description,
            related_type=related_type,
            related_id=related_id
        )
        
        db.session.add(credit_record)
        
        try:
            db.session.commit()
            MessageService.notify_credit_score_changed(user.id, score_change, new_score, description)
            return credit_record
        except Exception as e:
            db.session.rollback()
            return None
    
    @staticmethod
    def get_user_credit_records(user_id, page=1, per_page=20):
        query = CreditRecord.query.filter_by(user_id=user_id).order_by(CreditRecord.created_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        return pagination
    
    @staticmethod
    def complete_claim(user):
        return CreditService.update_credit_score(user, 'complete_claim', 'claim')
    
    @staticmethod
    def publish_item(user):
        return CreditService.update_credit_score(user, 'publish_item', 'item')
    
    @staticmethod
    def cancel_claim(user):
        return CreditService.update_credit_score(user, 'cancel_claim', 'claim')
    
    @staticmethod
    def report_fraud_claim(user):
        return CreditService.update_credit_score(user, 'fraud_claim', 'claim')
    
    @staticmethod
    def report_fraud_item(user):
        return CreditService.update_credit_score(user, 'report_item', 'item')
    
    @staticmethod
    def successful_pickup(user):
        return CreditService.update_credit_score(user, 'successful_pickup', 'claim')
