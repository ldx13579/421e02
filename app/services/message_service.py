from app import db
from app.models import Message
from datetime import datetime

class MessageService:
    
    @staticmethod
    def send_message(user_id, title, content, msg_type, related_type=None, related_id=None, sender_id=None):
        message = Message(
            user_id=user_id,
            title=title,
            content=content,
            type=msg_type,
            related_type=related_type,
            related_id=related_id,
            sender_id=sender_id
        )
        db.session.add(message)
        try:
            db.session.commit()
            return message
        except Exception as e:
            db.session.rollback()
            return None
    
    @staticmethod
    def notify_claim_submitted(publisher_id, item_title, claimant_name, claim_id):
        title = f"您的物品\"{item_title}\"收到新的认领申请"
        content = f"用户 {claimant_name} 提交了认领申请，请及时审核。"
        return MessageService.send_message(
            user_id=publisher_id,
            title=title,
            content=content,
            msg_type='claim_submitted',
            related_type='claim',
            related_id=claim_id
        )
    
    @staticmethod
    def notify_claim_approved(claimant_id, item_title, publisher_name, claim_id):
        title = f"您的认领申请已通过"
        content = f"您对物品\"{item_title}\"的认领申请已被发布者 {publisher_name} 确认通过。"
        return MessageService.send_message(
            user_id=claimant_id,
            title=title,
            content=content,
            msg_type='claim_approved',
            related_type='claim',
            related_id=claim_id
        )
    
    @staticmethod
    def notify_claim_rejected(claimant_id, item_title, publisher_name, reject_reason, claim_id):
        title = f"您的认领申请已被拒绝"
        content = f"您对物品\"{item_title}\"的认领申请已被发布者 {publisher_name} 拒绝。拒绝原因：{reject_reason if reject_reason else '未提供'}"
        return MessageService.send_message(
            user_id=claimant_id,
            title=title,
            content=content,
            msg_type='claim_rejected',
            related_type='claim',
            related_id=claim_id
        )
    
    @staticmethod
    def notify_item_liked(item_id, item_title, publisher_id, liker_name):
        title = f"您的物品\"{item_title}\"获得了点赞"
        content = f"用户 {liker_name} 点赞了您的招领信息。"
        return MessageService.send_message(
            user_id=publisher_id,
            title=title,
            content=content,
            msg_type='item_liked',
            related_type='item',
            related_id=item_id
        )
    
    @staticmethod
    def notify_credit_score_changed(user_id, score_change, new_score, reason):
        title = "您的信用分发生了变动"
        if score_change > 0:
            content = f"您的信用分增加了 {score_change} 分，当前信用分为 {new_score} 分。原因：{reason}"
        else:
            content = f"您的信用分减少了 {abs(score_change)} 分，当前信用分为 {new_score} 分。原因：{reason}"
        return MessageService.send_message(
            user_id=user_id,
            title=title,
            content=content,
            msg_type='credit_changed',
            related_type='credit',
            related_id=user_id
        )
    
    @staticmethod
    def notify_item_status_changed(user_id, item_title, old_status, new_status):
        title = f"您的物品\"{item_title}\"状态已更新"
        content = f"您发布的招领信息\"{item_title}\"状态已从 {old_status} 变更为 {new_status}。"
        return MessageService.send_message(
            user_id=user_id,
            title=title,
            content=content,
            msg_type='item_status_changed',
            related_type='item',
            related_id=None
        )
