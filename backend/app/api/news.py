"""
新闻API接口 - 提供实时新闻和政策信息
"""
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import asyncio
import logging

from app.database import get_db
from app.api.dependencies import get_current_user
from app.schemas.news import (
    NewsResponse, NewsListResponse, NewsAnalysisRequest, 
    NewsAnalysisResponse, NewsFavoriteResponse, NewsShareRequest, 
    NewsShareResponse, NewsSearchResponse
)
from app.services.news_service import news_aggregator
from app.models.news import News, NewsAnalysis, NewsFavorite, NewsShare
from app.models.user import User
from app.core.llm import llm_service
from app.utils.pdf_generator import PDFGenerator

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/news")


@router.get("/latest", response_model=List[NewsSearchResponse])
async def get_latest_news(
    limit: int = Query(20, ge=1, le=50),
    category: str = Query("policy", description="新闻分类: policy, telegraph")
):
    """
    获取最新新闻
    
    参数:
    - limit: 返回数量限制
    - category: 新闻分类
        - policy: 国家政策
        - telegraph: 新闻快讯
    """
    try:
        if category == "policy":
            news_list = await news_aggregator.get_policy_news(limit)
        elif category == "telegraph":
            news_list = await news_aggregator.get_news_telegraph(limit)
        else:
            # 默认返回政策新闻
            news_list = await news_aggregator.get_policy_news(limit)
        
        # 转换为响应格式
        response_list = []
        for news in news_list:
            response_item = NewsSearchResponse(
                title=news.get('title', ''),
                content=news.get('content', ''),
                summary=news.get('content', '')[:200] + '...' if len(news.get('content', '')) > 200 else news.get('content', ''),
                source=news.get('source', ''),
                published_at=news.get('published_at', datetime.now()),
                is_local=False,
                url=news.get('url', '')
            )
            response_list.append(response_item)
        
        return response_list
    except Exception as e:
        logger.error(f"获取最新新闻失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取新闻失败: {str(e)}")


@router.get("/search", response_model=List[NewsSearchResponse])
async def search_news(
    query: str = Query(..., description="搜索关键词"),
    category: str = Query("all", description="新闻分类"),
    limit: int = Query(10, ge=1, le=30)
):
    """
    搜索新闻
    
    参数:
    - query: 搜索关键词
    - category: 新闻分类
    - limit: 返回数量限制
    """
    try:
        news_list = await news_aggregator.search_news(query, category, limit)
        
        # 转换为响应格式
        response_list = []
        for news in news_list:
            response_item = NewsSearchResponse(
                title=news.get('title', ''),
                content=news.get('content', ''),
                summary=news.get('content', '')[:200] + '...' if len(news.get('content', '')) > 200 else news.get('content', ''),
                source=news.get('source', ''),
                published_at=news.get('published_at', datetime.now()),
                is_local=False,
                url=news.get('url', '')
            )
            response_list.append(response_item)
        
        return response_list
    except Exception as e:
        logger.error(f"搜索新闻失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")


from pydantic import BaseModel

@router.post("/analyze")
async def analyze_news(
    request: NewsAnalysisRequest,
    background_tasks: BackgroundTasks = BackgroundTasks(),
    current_user: User = Depends(get_current_user)
):
    """
    分析新闻内容并生成AI报告
    
    参数:
    - title: 新闻标题
    - content: 新闻内容
    - source: 新闻来源
    - url: 新闻链接
    """
    try:
        # 构建分析提示词
        analysis_prompt = f"""请对以下新闻进行深度解读，帮助读者理解新闻中的专业知识。

新闻标题：{request.title}
新闻内容：{request.content[:1500]}
来源：{request.source or '未知'}

请返回JSON（不要markdown标记）：
{{
  "summary": "一句大白话概括新闻（60字以内）",
  "concepts": ["关键词1","关键词2","关键词3","关键词4"],
  "policy_goal": "核心要义（50字以内）",
  "market_impact": "市场影响（60字以内）",
  "personal_impact": "与普通人的关系（60字以内）",
  "risk_warning": "注意事项（40字以内）",
  "investment_advice": "建议（40字以内）",
  "sentiment_score": "积极/中性/消极",
  "importance_level": "高/中/低",
  "time_sensitivity": "紧急/一般/长期",
  "knowledge_chain": {{
    "keywords": ["关键词1","关键词2","关键词3"],
    "chains": [
      {{
        "keyword": "关键词",
        "definition": "通俗解释是什么（50字）",
        "context": "在本新闻中的角色（50字）",
        "extensions": [
          {{"type":"cause","title":"背景原因","content":"说明（40字）"}},
          {{"type":"effect","title":"带来影响","content":"说明（40字）"}},
          {{"type":"example","title":"打个比方","content":"生活类比（40字）"}}
        ],
        "related": ["关联概念1","关联概念2"]
      }}
    ]
  }}
}}

要求：
1. chains数组3-4个元素，每个对应一个关键术语
2. 每个chain的extensions 3个即可
3. 语言通俗接地气，让不懂金融的人也能理解
4. definition要结合本条新闻
5. type可选: cause/effect/example/related/tip"""
        
        # 调用LLM进行分析
        from app.core.llm import llm_service
        from langchain_core.messages import HumanMessage, SystemMessage
        
        llm = llm_service.get_llm()
        messages = [
            SystemMessage(content="你是一个专业的金融新闻分析师，请对新闻进行深度分析。"),
            HumanMessage(content=analysis_prompt)
        ]
        
        response = llm.invoke(messages)
        analysis_result = response.content
        
        # 解析分析结果
        try:
            import json
            import re
            
            # 清理LLM输出
            clean_result = analysis_result.strip()
            
            # 移除markdown代码块标记
            if clean_result.startswith('```'):
                clean_result = re.sub(r'^```(?:json)?\s*\n?', '', clean_result)
                clean_result = re.sub(r'\n?\s*```\s*$', '', clean_result)
            
            # 提取最外层的JSON对象（贪婪匹配）
            json_match = re.search(r'\{.*\}', clean_result, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                analysis_data = json.loads(json_str)
            else:
                analysis_data = json.loads(clean_result)
            
            # 确保concepts是列表
            if 'concepts' in analysis_data and isinstance(analysis_data['concepts'], str):
                analysis_data['concepts'] = [c.strip() for c in analysis_data['concepts'].split(',')]
                
        except Exception as e:
            logger.warning(f"JSON解析失败: {e}")
            logger.warning(f"原始输出前500字: {analysis_result[:500]}")
            
            # JSON解析失败时，尝试手动提取字段
            analysis_data = {
                "summary": "暂无摘要",
                "concepts": [],
                "policy_goal": "待分析",
                "market_impact": "请关注市场动态",
                "personal_impact": "请关注相关政策变化",
                "risk_warning": "投资有风险，请谨慎决策",
                "investment_advice": "建议咨询专业投资顾问",
                "sentiment_score": "中性",
                "importance_level": "中",
                "time_sensitivity": "一般"
            }
            
            # 尝试从不完整JSON中提取部分字段
            try:
                summary_match = re.search(r'"summary"\s*:\s*"([^"]*)"', analysis_result)
                if summary_match:
                    analysis_data["summary"] = summary_match.group(1)
                
                concepts_match = re.search(r'"concepts"\s*:\s*\[(.*?)\]', analysis_result)
                if concepts_match:
                    concepts_str = concepts_match.group(1)
                    analysis_data["concepts"] = [c.strip().strip('"') for c in concepts_str.split(',') if c.strip().strip('"')]
                
                for field in ["policy_goal", "market_impact", "personal_impact", "risk_warning", "investment_advice"]:
                    field_match = re.search(rf'"{field}"\s*:\s*"([^"]*)"', analysis_result)
                    if field_match:
                        analysis_data[field] = field_match.group(1)
                
                # 尝试提取knowledge_chain
                kc_match = re.search(r'"knowledge_chain"\s*:\s*(\{.*)', analysis_result, re.DOTALL)
                if kc_match:
                    kc_str = kc_match.group(1)
                    # 尝试找到匹配的闭合括号
                    depth = 0
                    end_idx = 0
                    for i, ch in enumerate(kc_str):
                        if ch == '{':
                            depth += 1
                        elif ch == '}':
                            depth -= 1
                            if depth == 0:
                                end_idx = i + 1
                                break
                    if end_idx > 0:
                        try:
                            analysis_data["knowledge_chain"] = json.loads(kc_str[:end_idx])
                        except:
                            pass
            except Exception:
                pass
        
        # 生成PDF报告
        try:
            from app.utils.pdf_generator import PDFGenerator
            pdf_generator = PDFGenerator()
            
            # 生成PDF文件
            pdf_path = await pdf_generator.generate_news_analysis_report(
                title=request.title,
                content=request.content,
                source=request.source or "未知来源",
                analysis_data=analysis_data,
                user_name=current_user.username if current_user else "用户"
            )
            
            # 构建下载URL
            import os
            filename = os.path.basename(pdf_path)
            download_url = f"http://localhost:8000/api/user/news/download/{filename}"
            
            return {
                "success": True,
                "message": "分析完成",
                "analysis": analysis_data,
                "pdf_path": filename,
                "download_url": download_url
            }
            
        except Exception as pdf_error:
            logger.warning(f"PDF生成失败: {pdf_error}")
            # PDF生成失败时返回基本分析结果
            return {
                "success": True,
                "message": "分析完成（PDF生成失败）",
                "analysis": analysis_data,
                "pdf_path": "analysis_report.txt",
                "download_url": "http://localhost:8000/api/user/news/download/analysis_report.txt"
            }
        
    except Exception as e:
        logger.error(f"新闻分析失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


@router.post("/analyze-test")
async def analyze_news_test(request: NewsAnalysisRequest):
    """
    测试版新闻分析接口 - 无需认证
    """
    try:
        # 构建分析提示词
        analysis_prompt = f"""请对以下新闻进行深度解读，帮助读者理解新闻中的专业知识。

新闻标题：{request.title}
新闻内容：{request.content[:1500]}
来源：{request.source or '未知'}

请返回JSON（不要markdown标记）：
{{
  "summary": "一句大白话概括新闻（60字以内）",
  "concepts": ["关键词1","关键词2","关键词3","关键词4"],
  "policy_goal": "核心要义（50字以内）",
  "market_impact": "市场影响（60字以内）",
  "personal_impact": "与普通人的关系（60字以内）",
  "risk_warning": "注意事项（40字以内）",
  "investment_advice": "建议（40字以内）",
  "sentiment_score": "积极/中性/消极",
  "importance_level": "高/中/低",
  "time_sensitivity": "紧急/一般/长期",
  "knowledge_chain": {{
    "keywords": ["关键词1","关键词2","关键词3"],
    "chains": [
      {{
        "keyword": "关键词",
        "definition": "通俗解释是什么（50字）",
        "context": "在本新闻中的角色（50字）",
        "extensions": [
          {{"type":"cause","title":"背景原因","content":"说明（40字）"}},
          {{"type":"effect","title":"带来影响","content":"说明（40字）"}},
          {{"type":"example","title":"打个比方","content":"生活类比（40字）"}}
        ],
        "related": ["关联概念1","关联概念2"]
      }}
    ]
  }}
}}

要求：
1. chains数组3-4个元素，每个对应一个关键术语
2. 每个chain的extensions 3个即可
3. 语言通俗接地气，让不懂金融的人也能理解
4. definition要结合本条新闻
5. type可选: cause/effect/example/related/tip"""
        
        # 调用LLM进行分析
        from app.core.llm import llm_service
        from langchain_core.messages import HumanMessage, SystemMessage
        
        llm = llm_service.get_llm()
        messages = [
            SystemMessage(content="你是一个专业的金融新闻分析师，请对新闻进行深度分析。"),
            HumanMessage(content=analysis_prompt)
        ]
        
        response = llm.invoke(messages)
        analysis_result = response.content
        
        # 解析分析结果 - 优化版
        try:
            import json
            import re
            
            # 清理LLM输出
            clean_result = analysis_result.strip()
            
            # 移除markdown代码块标记
            if clean_result.startswith('```'):
                clean_result = re.sub(r'^```(?:json)?\s*\n?', '', clean_result)
                clean_result = re.sub(r'\n?\s*```\s*$', '', clean_result)
            
            # 提取最外层的JSON对象（贪婪匹配）
            json_match = re.search(r'\{.*\}', clean_result, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                analysis_data = json.loads(json_str)
            else:
                analysis_data = json.loads(clean_result)
            
            # 确保concepts是列表
            if 'concepts' in analysis_data and isinstance(analysis_data['concepts'], str):
                analysis_data['concepts'] = [c.strip() for c in analysis_data['concepts'].split(',')]
                
        except Exception as e:
            logger.warning(f"JSON解析失败: {e}")
            logger.warning(f"原始输出前500字: {analysis_result[:500]}")
            # 如果JSON解析失败，尝试从不完整输出中提取
            analysis_data = {
                "summary": "暂无摘要",
                "concepts": [],
                "policy_goal": "待分析",
                "market_impact": "请关注市场动态",
                "personal_impact": "请关注相关政策变化",
                "risk_warning": "投资有风险，请谨慎决策",
                "investment_advice": "建议咨询专业投资顾问",
                "sentiment_score": "中性",
                "importance_level": "中",
                "time_sensitivity": "一般"
            }
            try:
                summary_match = re.search(r'"summary"\s*:\s*"([^"]*)"', analysis_result)
                if summary_match:
                    analysis_data["summary"] = summary_match.group(1)
                concepts_match = re.search(r'"concepts"\s*:\s*\[(.*?)\]', analysis_result)
                if concepts_match:
                    analysis_data["concepts"] = [c.strip().strip('"') for c in concepts_match.group(1).split(',') if c.strip().strip('"')]
                for field in ["policy_goal", "market_impact", "personal_impact", "risk_warning"]:
                    field_match = re.search(rf'"{field}"\s*:\s*"([^"]*)"', analysis_result)
                    if field_match:
                        analysis_data[field] = field_match.group(1)
            except Exception:
                pass
        
        # 生成PDF报告
        try:
            from app.utils.pdf_generator import PDFGenerator
            pdf_generator = PDFGenerator()
            
            # 生成PDF文件
            pdf_path = await pdf_generator.generate_news_analysis_report(
                title=request.title,
                content=request.content,
                source=request.source or "未知来源",
                analysis_data=analysis_data,
                user_name="测试用户"
            )
            
            # 构建下载URL
            import os
            filename = os.path.basename(pdf_path)
            download_url = f"http://localhost:8000/api/user/news/download/{filename}"
            
            return {
                "success": True,
                "message": "分析完成",
                "analysis": analysis_data,
                "raw_llm_output": analysis_result,  # 添加原始输出用于调试
                "pdf_path": filename,
                "download_url": download_url
            }
            
        except Exception as pdf_error:
            logger.warning(f"PDF生成失败: {pdf_error}")
            # PDF生成失败时返回基本分析结果
            return {
                "success": True,
                "message": "分析完成（PDF生成失败）",
                "analysis": analysis_data,
                "raw_llm_output": analysis_result,
                "pdf_path": "analysis_report.txt",
                "download_url": "http://localhost:8000/api/user/news/download/analysis_report.txt"
            }
        
    except Exception as e:
        logger.error(f"新闻分析失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


@router.get("/download/{filename}")
async def download_report(filename: str):
    """下载分析报告"""
    from fastapi.responses import FileResponse
    import os
    
    filepath = os.path.join("exports", filename)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="文件不存在")
    
    return FileResponse(
        path=filepath,
        filename=filename,
        media_type="application/pdf"
    )


@router.post("/favorite/{news_id}")
async def favorite_news(
    news_id: int,
    title: str,
    content: str,
    source: Optional[str] = None,
    url: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    收藏新闻
    
    参数:
    - news_id: 新闻ID（可以是外部新闻的临时ID）
    - title: 新闻标题
    - content: 新闻内容
    - source: 新闻来源
    - url: 新闻链接
    """
    try:
        # 检查是否已收藏
        existing_favorite = db.query(NewsFavorite).filter(
            NewsFavorite.user_id == current_user.id,
            NewsFavorite.external_news_id == str(news_id)
        ).first()
        
        if existing_favorite:
            raise HTTPException(status_code=400, detail="已收藏该新闻")
        
        # 创建收藏记录
        favorite = NewsFavorite(
            user_id=current_user.id,
            external_news_id=str(news_id),
            news_title=title,
            news_content=content,
            news_source=source,
            news_url=url
        )
        
        db.add(favorite)
        db.commit()
        db.refresh(favorite)
        
        return {
            "success": True,
            "message": "收藏成功",
            "favorite_id": favorite.id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"收藏新闻失败: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"收藏失败: {str(e)}")


@router.delete("/favorite/{news_id}")
async def unfavorite_news(
    news_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """取消收藏新闻"""
    try:
        favorite = db.query(NewsFavorite).filter(
            NewsFavorite.user_id == current_user.id,
            NewsFavorite.external_news_id == str(news_id)
        ).first()
        
        if not favorite:
            raise HTTPException(status_code=404, detail="收藏记录不存在")
        
        db.delete(favorite)
        db.commit()
        
        return {
            "success": True,
            "message": "取消收藏成功"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"取消收藏失败: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"取消收藏失败: {str(e)}")


@router.get("/favorites")
async def get_user_favorites(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户收藏的新闻"""
    try:
        favorites = db.query(NewsFavorite).filter(
            NewsFavorite.user_id == current_user.id
        ).order_by(NewsFavorite.created_at.desc()).all()
        
        result = []
        for favorite in favorites:
            result.append({
                "id": favorite.id,
                "news_id": favorite.external_news_id,
                "title": favorite.news_title,
                "content": favorite.news_content,
                "source": favorite.news_source,
                "url": favorite.news_url,
                "created_at": favorite.created_at
            })
        
        return result
        
    except Exception as e:
        logger.error(f"获取收藏列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取收藏列表失败: {str(e)}")


@router.post("/share")
async def share_news(
    news_id: int,
    title: str,
    share_type: str = "link",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    分享新闻
    
    参数:
    - news_id: 新闻ID
    - title: 新闻标题
    - share_type: 分享类型 (link, pdf, image)
    """
    try:
        # 生成分享链接或文件
        if share_type == "link":
            share_url = f"http://localhost:3000/news/{news_id}"
        elif share_type == "pdf":
            # 这里可以生成PDF分享文件
            share_url = f"http://localhost:8000/api/user/news/share/pdf/{news_id}"
        else:
            share_url = f"http://localhost:3000/news/{news_id}/image"
        
        # 记录分享
        share_record = NewsShare(
            user_id=current_user.id,
            external_news_id=str(news_id),
            share_type=share_type,
            share_url=share_url
        )
        
        db.add(share_record)
        db.commit()
        
        return {
            "success": True,
            "message": "分享成功",
            "share_url": share_url
        }
        
    except Exception as e:
        logger.error(f"分享新闻失败: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"分享失败: {str(e)}")


@router.get("/categories")
async def get_news_categories():
    """获取新闻分类"""
    return {
        "categories": [
            {"key": "policy", "name": "国家政策"},
            {"key": "telegraph", "name": "新闻快讯"}
        ]
    }


@router.get("/sources")
async def get_news_sources():
    """获取新闻来源"""
    return {
        "sources": [
            {"key": "xinhua_finance", "name": "新华财经"},
            {"key": "people_finance", "name": "人民网财经"},
            {"key": "sina_finance", "name": "新浪财经"},
            {"key": "eastmoney", "name": "东方财富"},
            {"key": "caixin", "name": "财新网"},
            {"key": "ftchinese", "name": "FT中文网"},
            {"key": "pboc", "name": "央行"},
            {"key": "csrc", "name": "证监会"},
            {"key": "cbirc", "name": "银保监会"},
            {"key": "mof", "name": "财政部"}
        ]
    }