"""
学习提醒服务
"""
from datetime import datetime, timedelta
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.user import User
from app.models.learning import UserStats, StudyList, StudyListStatus
from app.models.achievement import LearningStreak
import logging

logger = logging.getLogger(__name__)


class ReminderService:
    """学习提醒服务"""
    
    def __init__(self):
        # 延迟初始化数据库连接，避免循环导入
        pass
    
    def _get_db(self):
        """获取数据库会话"""
        return SessionLocal()
    
    def get_daily_reminders(self) -> List[Dict[str, Any]]:
        """获取每日提醒列表"""
        reminders = []
        db = self._get_db()
        
        try:
            # 获取所有用户
            users = db.query(User).all()
            
            for user in users:
                user_reminders = self._get_user_reminders(user, db)
                if user_reminders:
                    reminders.extend(user_reminders)
            
            return reminders
            
        except Exception as e:
            logger.error(f"获取每日提醒失败: {e}")
            return []
        finally:
            db.close()
    
    def _get_user_reminders(self, user: User, db: Session) -> List[Dict[str, Any]]:
        """获取单个用户的提醒"""
        reminders = []
        
        # 获取用户统计
        stats = db.query(UserStats).filter(UserStats.user_id == user.id).first()
        
        # 获取学习连续天数
        streak = db.query(LearningStreak).filter(LearningStreak.user_id == user.id).first()
        
        # 获取待学习清单
        pending_items = db.query(StudyList).filter(
            StudyList.user_id == user.id,
            StudyList.status == StudyListStatus.PENDING
        ).count()
        
        # 检查是否需要提醒
        today = datetime.now().date()
        
        # 1. 连续学习中断提醒
        if streak and streak.last_activity_date:
            last_date = streak.last_activity_date.date()
            days_since_last = (today - last_date).days
            
            if days_since_last == 1:
                reminders.append({
                    'user_id': user.id,
                    'type': 'streak_break_warning',
                    'title': '保持学习连续性',
                    'message': f'您已连续学习{streak.current_streak}天，今天继续学习保持记录吧！',
                    'priority': 'high'
                })
            elif days_since_last > 1 and streak.current_streak > 0:
                reminders.append({
                    'user_id': user.id,
                    'type': 'streak_broken',
                    'title': '学习连续性已中断',
                    'message': f'您的{streak.current_streak}天学习记录已中断，重新开始学习之旅吧！',
                    'priority': 'medium'
                })
        
        # 2. 学习清单提醒
        if pending_items > 0:
            reminders.append({
                'user_id': user.id,
                'type': 'study_list_reminder',
                'title': '学习清单待完成',
                'message': f'您有{pending_items}个待学习项目，继续您的学习计划吧！',
                'priority': 'medium'
            })
        
        # 3. 每日学习目标提醒
        if not stats or stats.study_hours < 1:  # 假设每日目标1小时
            reminders.append({
                'user_id': user.id,
                'type': 'daily_goal',
                'title': '每日学习目标',
                'message': '今天还没有开始学习，设定一个小目标开始吧！',
                'priority': 'low'
            })
        
        # 4. 周末学习提醒
        if today.weekday() >= 5:  # 周六或周日
            reminders.append({
                'user_id': user.id,
                'type': 'weekend_learning',
                'title': '周末充电时间',
                'message': '周末是提升自己的好时机，来学习一些新的金融知识吧！',
                'priority': 'low'
            })
        
        return reminders
    
    def send_reminder_notification(self, reminder: Dict[str, Any]) -> bool:
        """发送提醒通知（这里可以集成邮件、短信、推送等）"""
        try:
            # 这里可以集成实际的通知服务
            # 比如邮件服务、短信服务、推送通知等
            
            logger.info(f"发送提醒通知: 用户{reminder['user_id']}, 类型{reminder['type']}, 标题{reminder['title']}")
            
            # 模拟发送成功
            return True
            
        except Exception as e:
            logger.error(f"发送提醒通知失败: {e}")
            return False
    
    def get_user_reminders_api(self, user_id: int) -> List[Dict[str, Any]]:
        """API接口：获取用户提醒"""
        db = self._get_db()
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return []
            
            return self._get_user_reminders(user, db)
            
        except Exception as e:
            logger.error(f"获取用户提醒失败: {e}")
            return []
        finally:
            db.close()
    
    def mark_reminder_read(self, user_id: int, reminder_type: str) -> bool:
        """标记提醒为已读"""
        try:
            # 这里可以实现提醒已读状态的持久化
            # 比如存储到数据库中
            
            logger.info(f"标记提醒已读: 用户{user_id}, 类型{reminder_type}")
            return True
            
        except Exception as e:
            logger.error(f"标记提醒已读失败: {e}")
            return False


# 全局提醒服务实例
reminder_service = ReminderService()