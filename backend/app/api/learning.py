from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
import os
from datetime import datetime
import logging
import json
from app.database import get_db
from app.api.dependencies import get_current_user
from app.models.learning import (
    LearningRecord, LearningType,
    StudyList, StudyListStatus,
    Favorite, FavoriteType,
    UserStats
)
from app.models.achievement import Achievement, UserAchievement, LearningStreak, AchievementType
from app.models.user import User
from app.schemas.learning import (
    LearningRecordCreate, LearningRecordResponse,
    StudyListCreate, StudyListUpdate, StudyListResponse,
    FavoriteCreate, FavoriteResponse,
    UserStatsResponse, UserDashboardStats, WeeklyActivity, ConceptMastery
)
from app.schemas.achievement import AchievementResponse, UserAchievementResponse, LearningStreakResponse
from app.utils.export_utils import export_to_excel
from app.services.reminder_service import reminder_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/learning")


# ==================== Learning Records ====================
@router.get("/records", response_model=List[LearningRecordResponse])
def get_learning_records(
    type: LearningType = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取学习记录列表"""
    query = db.query(LearningRecord).filter(LearningRecord.user_id == current_user.id)
    if type:
        query = query.filter(LearningRecord.type == type)
    records = query.order_by(LearningRecord.created_at.desc()).offset(skip).limit(limit).all()
    return records


@router.post("/records", response_model=LearningRecordResponse)
def create_learning_record(
    record: LearningRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建学习记录"""
    # 将字符串类型转换为 LearningType 枚举
    learning_type = _str_to_learning_type(record.type)

    db_record = LearningRecord(
        user_id=current_user.id,
        type=learning_type,
        title=record.title,
        content=record.content,
        source_id=record.source_id,
        source_type=record.source_type
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)

    # 更新用户统计
    update_user_stats(db, current_user.id, learning_type)

    return db_record


@router.post("/records-test", response_model=LearningRecordResponse)
def create_learning_record_test(record: LearningRecordCreate, db: Session = Depends(get_db)):
    """创建学习记录 - 测试版本（无需认证）"""
    # 使用测试用户ID
    test_user_id = 1

    # 将字符串类型转换为 LearningType 枚举
    learning_type = _str_to_learning_type(record.type)

    db_record = LearningRecord(
        user_id=test_user_id,
        type=learning_type,
        title=record.title,
        content=record.content,
        source_id=record.source_id,
        source_type=record.source_type
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)

    return db_record


# ==================== Study List ====================
@router.get("/list", response_model=List[StudyListResponse])
def get_study_list(
    status: StudyListStatus = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取学习清单"""
    query = db.query(StudyList).filter(StudyList.user_id == current_user.id)
    if status:
        query = query.filter(StudyList.status == status)
    items = query.order_by(StudyList.created_at.desc()).all()
    return items


@router.post("/list", response_model=StudyListResponse)
def add_to_study_list(
    item: StudyListCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """添加学习项"""
    # 检查是否已存在
    existing = db.query(StudyList).filter(
        StudyList.user_id == current_user.id,
        StudyList.content_id == item.content_id,
        StudyList.content_type == item.content_type
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="该内容已在学习清单中")

    db_item = StudyList(
        user_id=current_user.id,
        content_id=item.content_id,
        content_type=item.content_type,
        title=item.title,
        status=item.status,
        progress=item.progress
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@router.put("/list/{item_id}/status", response_model=StudyListResponse)
def update_study_item_status(
    item_id: int,
    update: StudyListUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新学习项状态"""
    item = db.query(StudyList).filter(
        StudyList.id == item_id,
        StudyList.user_id == current_user.id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="学习项不存在")

    if update.status is not None:
        item.status = update.status
    if update.progress is not None:
        item.progress = update.progress

    db.commit()
    db.refresh(item)
    return item


@router.delete("/list/{item_id}")
def remove_from_study_list(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除学习项"""
    item = db.query(StudyList).filter(
        StudyList.id == item_id,
        StudyList.user_id == current_user.id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="学习项不存在")

    db.delete(item)
    db.commit()
    return {"message": "删除成功"}


# ==================== Favorites ====================
@router.get("/favorites", response_model=List[FavoriteResponse])
def get_favorites(
    type: str = None,  # Changed from FavoriteType to str
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取收藏列表"""
    query = db.query(Favorite).filter(Favorite.user_id == current_user.id)
    if type:
        query = query.filter(Favorite.content_type == type)
    favorites = query.order_by(Favorite.created_at.desc()).all()
    return favorites


@router.post("/favorites", response_model=FavoriteResponse)
def add_favorite(
    favorite: FavoriteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """添加收藏"""
    # 将字符串类型转换为 FavoriteType 枚举
    content_type = _str_to_favorite_type(favorite.content_type)

    # 检查是否已存在
    existing = db.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.content_id == favorite.content_id,
        Favorite.content_type == content_type
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="该内容已收藏")

    db_favorite = Favorite(
        user_id=current_user.id,
        content_id=favorite.content_id,
        content_type=content_type,
        title=favorite.title,
        content=favorite.content
    )
    db.add(db_favorite)
    db.commit()
    db.refresh(db_favorite)

    # 更新收藏统计
    update_favorites_count(db, current_user.id)

    return db_favorite


@router.delete("/favorites/{favorite_id}")
def remove_favorite(
    favorite_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """取消收藏"""
    favorite = db.query(Favorite).filter(
        Favorite.id == favorite_id,
        Favorite.user_id == current_user.id
    ).first()

    if not favorite:
        raise HTTPException(status_code=404, detail="收藏不存在")

    db.delete(favorite)
    db.commit()

    # 更新收藏统计
    update_favorites_count(db, current_user.id)

    return {"message": "取消收藏成功"}


# ==================== User Stats ====================
@router.get("/stats", response_model=UserStatsResponse)
def get_user_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户学习统计"""
    stats = db.query(UserStats).filter(UserStats.user_id == current_user.id).first()

    if not stats:
        # 创建默认统计
        stats = UserStats(user_id=current_user.id)
        db.add(stats)
        db.commit()
        db.refresh(stats)

    return stats


@router.get("/stats/dashboard", response_model=UserDashboardStats)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取仪表盘统计数据"""
    stats = db.query(UserStats).filter(UserStats.user_id == current_user.id).first()

    if not stats:
        stats = UserStats(user_id=current_user.id)
        db.add(stats)
        db.commit()

    # 解析JSON数据
    weekly_activity = []
    if stats.weekly_activity:
        try:
            data = json.loads(stats.weekly_activity)
            weekly_activity = [WeeklyActivity(**item) for item in data]
        except:
            weekly_activity = []

    if not weekly_activity:
        # 默认数据
        weekly_activity = [
            WeeklyActivity(day="周一", hours=0.5),
            WeeklyActivity(day="周二", hours=1.2),
            WeeklyActivity(day="周三", hours=0.8),
            WeeklyActivity(day="周四", hours=1.5),
            WeeklyActivity(day="周五", hours=0.6),
            WeeklyActivity(day="周六", hours=2.0),
            WeeklyActivity(day="周日", hours=1.0),
        ]

    concept_mastery = []
    if stats.concept_mastery:
        try:
            data = json.loads(stats.concept_mastery)
            concept_mastery = [ConceptMastery(**item) for item in data]
        except:
            concept_mastery = []

    if not concept_mastery:
        # 默认数据
        concept_mastery = [
            ConceptMastery(category="投资基础", score=75),
            ConceptMastery(category="风险管理", score=60),
            ConceptMastery(category="市场分析", score=45),
            ConceptMastery(category="金融工具", score=80),
            ConceptMastery(category="政策法规", score=55),
        ]

    return UserDashboardStats(
        questions_count=stats.questions_count if stats else 0,
        study_hours=stats.study_hours if stats else 0.0,
        concepts_mastered=stats.concepts_mastered if stats else 0,
        favorites_count=stats.favorites_count if stats else 0,
        weekly_activity=weekly_activity,
        concept_mastery=concept_mastery
    )


# ==================== Helper Functions ====================
def _str_to_learning_type(type_str: str) -> LearningType:
    """将字符串转换为 LearningType 枚举"""
    if isinstance(type_str, LearningType):
        return type_str

    type_mapping = {
        "qa": LearningType.QA,
        "concept": LearningType.CONCEPT,
        "news": LearningType.NEWS,
    }
    return type_mapping.get(type_str.lower(), LearningType.QA)


def _str_to_favorite_type(type_str: str) -> FavoriteType:
    """将字符串转换为 FavoriteType 枚举"""
    if isinstance(type_str, FavoriteType):
        return type_str

    type_mapping = {
        "qa": FavoriteType.QA,
        "concept": FavoriteType.CONCEPT,
        "news": FavoriteType.NEWS,
    }
    return type_mapping.get(type_str.lower(), FavoriteType.QA)


def update_user_stats(db: Session, user_id: int, learning_type):
    """更新用户统计（兼容字符串和枚举类型）"""
    stats = db.query(UserStats).filter(UserStats.user_id == user_id).first()

    if not stats:
        stats = UserStats(user_id=user_id)
        db.add(stats)

    # 处理字符串或枚举类型的比较
    type_value = learning_type.value if hasattr(learning_type, 'value') else learning_type

    if type_value == "qa" or learning_type == LearningType.QA:
        stats.questions_count += 1
    elif type_value == "concept" or learning_type == LearningType.CONCEPT:
        stats.concept_analysis_count += 1
    elif type_value == "news" or learning_type == LearningType.NEWS:
        stats.news_analysis_count += 1

    db.commit()

    # 更新学习连续天数
    update_learning_streak(db, user_id)


def update_favorites_count(db: Session, user_id: int):
    """更新收藏数量"""
    stats = db.query(UserStats).filter(UserStats.user_id == user_id).first()

    if not stats:
        stats = UserStats(user_id=user_id)
        db.add(stats)

    count = db.query(Favorite).filter(Favorite.user_id == user_id).count()
    stats.favorites_count = count
    db.commit()


def update_learning_streak(db: Session, user_id: int):
    """更新学习连续天数"""
    from datetime import date, timedelta
    
    streak = db.query(LearningStreak).filter(LearningStreak.user_id == user_id).first()
    today = date.today()
    
    if not streak:
        streak = LearningStreak(
            user_id=user_id,
            current_streak=1,
            longest_streak=1,
            last_activity_date=datetime.now()
        )
        db.add(streak)
    else:
        last_date = streak.last_activity_date.date() if streak.last_activity_date else None
        
        if last_date == today:
            # 今天已经记录过，不更新
            return
        elif last_date == today - timedelta(days=1):
            # 连续学习
            streak.current_streak += 1
            if streak.current_streak > streak.longest_streak:
                streak.longest_streak = streak.current_streak
        else:
            # 中断了，重新开始
            streak.current_streak = 1
        
        streak.last_activity_date = datetime.now()
    
    db.commit()
    
    # 检查是否解锁连续学习成就
    check_and_unlock_achievements(db, user_id)


def check_and_unlock_achievements(db: Session, user_id: int):
    """检查并解锁成就"""
    stats = db.query(UserStats).filter(UserStats.user_id == user_id).first()
    streak = db.query(LearningStreak).filter(LearningStreak.user_id == user_id).first()
    
    if not stats:
        return
    
    # 获取所有成就定义
    achievements = db.query(Achievement).all()
    
    # 获取用户已解锁的成就
    unlocked_ids = set(
        ua.achievement_id for ua in 
        db.query(UserAchievement).filter(UserAchievement.user_id == user_id).all()
    )
    
    # 检查每个成就
    for achievement in achievements:
        if achievement.id in unlocked_ids:
            continue
        
        should_unlock = False
        
        if achievement.type == AchievementType.LEARNING_HOURS:
            should_unlock = stats.study_hours >= achievement.requirement
        elif achievement.type == AchievementType.QUESTIONS_COUNT:
            should_unlock = stats.questions_count >= achievement.requirement
        elif achievement.type == AchievementType.CONCEPTS_MASTERED:
            should_unlock = stats.concepts_mastered >= achievement.requirement
        elif achievement.type == AchievementType.FAVORITES_COUNT:
            should_unlock = stats.favorites_count >= achievement.requirement
        elif achievement.type == AchievementType.STREAK_DAYS and streak:
            should_unlock = streak.current_streak >= achievement.requirement
        
        if should_unlock:
            # 解锁成就
            user_achievement = UserAchievement(
                user_id=user_id,
                achievement_id=achievement.id
            )
            db.add(user_achievement)
    
    db.commit()


# ==================== Achievements ====================
@router.get("/achievements", response_model=List[AchievementResponse])
def get_all_achievements(db: Session = Depends(get_db)):
    """获取所有成就定义"""
    achievements = db.query(Achievement).all()
    return achievements


@router.get("/achievements/user", response_model=List[UserAchievementResponse])
def get_user_achievements(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户已解锁的成就"""
    user_achievements = db.query(UserAchievement).filter(
        UserAchievement.user_id == current_user.id
    ).order_by(UserAchievement.unlocked_at.desc()).all()
    return user_achievements


@router.put("/achievements/{achievement_id}/view")
def mark_achievement_viewed(
    achievement_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """标记成就为已查看"""
    user_achievement = db.query(UserAchievement).filter(
        UserAchievement.user_id == current_user.id,
        UserAchievement.achievement_id == achievement_id
    ).first()
    
    if not user_achievement:
        raise HTTPException(status_code=404, detail="成就不存在")
    
    user_achievement.is_viewed = True
    db.commit()
    
    return {"message": "已标记为查看"}


@router.get("/streak", response_model=LearningStreakResponse)
def get_learning_streak(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取学习连续天数"""
    streak = db.query(LearningStreak).filter(
        LearningStreak.user_id == current_user.id
    ).first()
    
    if not streak:
        return LearningStreakResponse(
            current_streak=0,
            longest_streak=0,
            last_activity_date=None
        )
    
    return streak


# ==================== Reminders ====================
@router.get("/reminders")
def get_user_reminders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户学习提醒"""
    try:
        reminders = reminder_service.get_user_reminders_api(current_user.id)
        return {"reminders": reminders}
    except Exception as e:
        logger.error(f"获取用户提醒失败: {e}")
        return {"reminders": []}


@router.post("/reminders/{reminder_type}/read")
def mark_reminder_read(
    reminder_type: str,
    current_user: User = Depends(get_current_user)
):
    """标记提醒为已读"""
    success = reminder_service.mark_reminder_read(current_user.id, reminder_type)
    return {"success": success}


# ==================== Recommendations ====================
@router.get("/recommendations")
def get_personalized_recommendations(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user)
):
    """获取个性化学习推荐（已弃用，前端改为本地书籍推荐）"""
    return {"recommendations": []}


@router.get("/learning-path/{concept}")
def get_learning_path(
    concept: str,
    current_user: User = Depends(get_current_user)
):
    """获取学习路径（已弃用）"""
    return {"path": [], "target_concept": concept}


# ==================== Export ====================
@router.post("/export")
def export_data(
    data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """导出数据为Excel或HTML"""
    try:
        print(f"[DEBUG] 导出请求: type={data.get('type')}, export_type={data.get('export_type')}")

        export_type = data.get('export_type', 'excel')
        data_type = data.get('type', 'comparison')

        # 确保导出目录存在（使用绝对路径）
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        export_dir = os.path.join(base_dir, 'exports')
        os.makedirs(export_dir, exist_ok=True)
        
        timestamp = int(datetime.now().timestamp() * 1000)
        
        if export_type == 'excel':
            # Excel导出
            filename = data.get('filename', f'export_{timestamp}.xlsx')
            filepath = os.path.join(export_dir, filename)
            
            print(f"[DEBUG] Excel导出: filename={filename}")
            
            if data_type == 'comparison':
                # 概念对比导出
                from app.utils.export_utils import ExportUtils
                
                export_data_dict = {
                    'concepts': data.get('concepts', []),
                    'comparison': data.get('comparison', []),
                    'summary': data.get('summary', ''),
                    'recommendations': data.get('recommendations', [])
                }
                
                print(f"[DEBUG] 导出数据: concepts={export_data_dict['concepts']}, comparison数量={len(export_data_dict['comparison'])}")
                print(f"[DEBUG] recommendations类型: {type(export_data_dict['recommendations'])}")
                print(f"[DEBUG] recommendations内容: {export_data_dict['recommendations']}")
                
                ExportUtils.export_table_to_excel(export_data_dict, filename)
                print(f"[DEBUG] Excel文件已生成: {filepath}")
            else:
                # 通用导出
                comparison_data = data.get('comparison', [])
                export_to_excel(comparison_data, filepath, data.get('concepts', []))
        else:
            # HTML导出
            print(f"[DEBUG] HTML导出: data_type={data_type}")
            
            if data_type == 'comparison':
                from app.utils.report_templates import generate_comparison_table_html
                
                concepts = data.get('concepts', [])
                comparison_items = data.get('comparison', [])
                
                print(f"[DEBUG] 对比概念: {concepts}, 对比项数量: {len(comparison_items)}")
                
                # 转换数据格式
                dimensions = []
                for item in comparison_items:
                    dimension_name = item.get('dimension', '维度')
                    values = item.get('values', [])
                    dimensions.append({
                        'name': dimension_name,
                        'concept1_value': values[0] if len(values) > 0 else '-',
                        'concept2_value': values[1] if len(values) > 1 else '-'
                    })
                
                html_content = generate_comparison_table_html(
                    concept1=concepts[0] if len(concepts) > 0 else '概念1',
                    concept2=concepts[1] if len(concepts) > 1 else '概念2',
                    comparison_data={
                        'dimensions': dimensions,
                        'summary': data.get('summary', ''),
                        'recommendations': data.get('recommendations', [])
                    }
                )
                
                # 保存HTML文件
                filename = data.get('filename', f'comparison_{timestamp}.html')
                filepath = os.path.join(export_dir, filename)
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(html_content)
                print(f"[DEBUG] HTML文件已生成: {filepath}")
            elif data_type == 'visual':
                # 单概念可视化HTML
                from app.utils.report_templates import generate_visual_report_html
                
                concept = data.get('concept', '金融概念')
                analysis_data = data.get('analysis_data', {})
                
                print(f"[DEBUG] 可视化概念: {concept}, 数据键: {list(analysis_data.keys())}")
                
                html_content = generate_visual_report_html(concept, analysis_data)
                
                filename = data.get('filename', f'visual_{timestamp}.html')
                filepath = os.path.join(export_dir, filename)
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(html_content)
                print(f"[DEBUG] HTML文件已生成: {filepath}")
            else:
                raise ValueError(f"不支持的数据类型: {data_type}")
        
        print(f"[DEBUG] 导出成功: {filename}")
        
        return {
            'success': True,
            'filename': filename,
            'download_url': f'/api/user/learning/download/{filename}'
        }
    except Exception as e:
        print(f"[ERROR] 导出失败: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"导出失败: {str(e)}")


@router.get("/download/{filename}")
def download_file(
    filename: str,
):
    """下载导出文件（无需认证，文件名本身具有唯一性）"""
    # 使用绝对路径
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    filepath = os.path.join(base_dir, 'exports', filename)

    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="文件不存在")
    
    # 根据文件扩展名确定media_type
    if filename.endswith('.xlsx'):
        media_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    elif filename.endswith('.html'):
        media_type = 'text/html'
    else:
        media_type = 'application/octet-stream'
    
    print(f"[DEBUG] 开始下载: {filename}, media_type={media_type}")
    
    return FileResponse(
        filepath,
        media_type=media_type,
        filename=filename
    )
