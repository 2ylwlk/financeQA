from sqlalchemy.orm import Session
from app.models.conversation import Conversation, Message, ConversationType
from app.models.user import User
from app.agents import qa_agent, concept_agent, analysis_agent
from app.core.memory import memory_service
from app.core.llm import llm_service
from typing import Optional, AsyncGenerator
import json


class ChatService:
    @staticmethod
    def create_conversation(db: Session, user: User, conv_type: str = "qa", title: str = None):
        """创建新对话"""
        conversation = Conversation(
            user_id=user.id,
            type=ConversationType(conv_type),
            title=title or "对话中..."
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        return conversation
    
    @staticmethod
    def get_conversation(db: Session, conversation_id: int, user: User):
        """获取对话"""
        conversation = db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == user.id
        ).first()
        return conversation
    
    @staticmethod
    def save_message(db: Session, conversation_id: int, role: str, content: str, meta_data: dict = None):
        """保存消息"""
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            meta_data=json.dumps(meta_data) if meta_data else None
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        return message
    
    @staticmethod
    def process_chat(db: Session, user: User, message: str, conversation_id: Optional[int], chat_type: str, output_mode: str = "text"):
        """处理聊天消息（使用RAG，非流式）"""
        if conversation_id:
            conversation = ChatService.get_conversation(db, conversation_id, user)
            if not conversation:
                conversation = ChatService.create_conversation(db, user, chat_type)
        else:
            conversation = ChatService.create_conversation(db, user, chat_type)
        
        ChatService.save_message(db, conversation.id, "user", message)
        
        if chat_type == "qa":
            memory = memory_service.get_memory(conversation.id)
            chat_history = memory.load_memory_variables({}).get("chat_history", [])

            # 先检索相关知识
            retrieval_steps = []
            try:
                from app.core.vector_store import vector_store_service
                retrieval_steps.append("正在检索知识库...")
                docs = vector_store_service.similarity_search(message, k=4)
                sources = [{"content": doc.page_content, "metadata": doc.metadata, "source": doc.metadata.get("source", "知识库")} for doc in docs]
                if sources:
                    source_names = list(set(s["source"] for s in sources))
                    retrieval_steps.append(f"已检索到 {len(sources)} 篇相关文档：{', '.join(source_names[:3])}")
                else:
                    retrieval_steps.append("未找到直接相关文档，将基于通用知识回答")
            except Exception as e:
                print(f"[WARNING] 检索知识库失败: {e}")
                sources = []
                retrieval_steps.append(f"知识库检索失败，将基于通用知识回答")

            retrieval_steps.append("正在生成回答...")

            try:
                response = qa_agent.run(message, chat_history)
                print(f"[DEBUG] QA Agent 返回: {response[:100]}...")
                retrieval_steps.append("回答生成完成")
            except Exception as e:
                print(f"[ERROR] QA Agent 执行失败: {e}")
                response = f"抱歉，处理您的问题时出现错误：{str(e)}"

            memory.save_context({"input": message}, {"output": response})

            result = {
                "conversation_id": conversation.id,
                "message": response,
                "sources": sources if sources else None,
                "metadata": {"type": "qa", "retrieval_steps": retrieval_steps},
                "output_mode": "text",
                "status": "success"
            }
        
        elif chat_type == "concept":
            try:
                print(f"[DEBUG] 开始概念分析: message={message}, mode={output_mode}")
                result_data = concept_agent.run(message, mode=output_mode)
                print(f"[DEBUG] 概念分析结果: status={result_data.get('status')}, keys={list(result_data.keys())}")
            except Exception as e:
                print(f"[ERROR] 概念分析异常: {e}")
                import traceback
                traceback.print_exc()
                
                result = {
                    "conversation_id": conversation.id,
                    "message": f"分析失败：{str(e)}",
                    "sources": [],
                    "metadata": {"type": "concept", "error": str(e)},
                    "output_mode": output_mode,
                    "status": "error"
                }
                
                ChatService.save_message(
                    db, 
                    conversation.id, 
                    "assistant", 
                    result["message"],
                    result.get("metadata")
                )
                
                return result
            
            status = result_data.get("status", "success")
            
            if status == "not_financial":
                result = {
                    "conversation_id": conversation.id,
                    "message": result_data.get("message", "抱歉，这不是金融概念。"),
                    "sources": [],
                    "metadata": {"type": "concept", "status": "not_financial"},
                    "output_mode": output_mode,
                    "status": "not_financial",
                    "validation": result_data.get("validation")
                }
            elif status == "not_comparable":
                result = {
                    "conversation_id": conversation.id,
                    "message": result_data.get("message", "这些概念不适合直接对比。"),
                    "sources": [],
                    "metadata": {"type": "concept", "status": "not_comparable"},
                    "output_mode": output_mode,
                    "status": "not_comparable",
                    "validation": result_data.get("validation"),
                    "suggestion": result_data.get("suggestion")
                }
            elif status == "mode_mismatch":
                result = {
                    "conversation_id": conversation.id,
                    "message": result_data.get("message", "输出模式不匹配。"),
                    "sources": [],
                    "metadata": {"type": "concept", "status": "mode_mismatch"},
                    "output_mode": output_mode,
                    "status": "mode_mismatch",
                    "validation": result_data.get("validation")
                }
            elif status == "error" or status == "api_limit":
                result = {
                    "conversation_id": conversation.id,
                    "message": result_data.get("message", "分析失败"),
                    "sources": result_data.get("sources", []),
                    "metadata": {"type": "concept", "status": status},
                    "output_mode": output_mode,
                    "status": status,
                    "validation": result_data.get("validation")
                }
            else:
                concept_type = result_data.get("concept_type", "single")
                
                if output_mode == "text":
                    result = {
                        "conversation_id": conversation.id,
                        "message": result_data.get("analysis", ""),
                        "sources": result_data.get("sources", []),
                        "metadata": {"type": "concept", "concept_type": concept_type},
                        "output_mode": "text",
                        "concept_type": concept_type,
                        "status": "success",
                        "validation": result_data.get("validation")
                    }
                elif output_mode == "table":
                    table_data = result_data.get("table_data", {})
                    print(f"[DEBUG] 表格数据: {table_data}")
                    
                    # 确保table_data有基本结构
                    if not table_data or table_data.get("error"):
                        print(f"[WARNING] 表格数据为空或有错误，使用默认结构")
                        table_data = {
                            "concepts": ["概念1", "概念2"],
                            "comparison": [
                                {"dimension": "定义", "values": ["分析中...", "分析中..."]},
                                {"dimension": "特点", "values": ["分析中...", "分析中..."]},
                                {"dimension": "风险", "values": ["分析中...", "分析中..."]},
                                {"dimension": "适用场景", "values": ["分析中...", "分析中..."]}
                            ],
                            "summary": "正在生成分析报告...",
                            "recommendations": [{"title": "建议", "description": "请稍后查看完整报告"}]
                        }
                    
                    # 继续处理
                    if True:
                        concepts = table_data.get('concepts', [])
                        summary = table_data.get('summary', '暂无总结')
                        message_text = f"概念对比：{', '.join(concepts)}\n\n{summary}"
                        
                        # 使用报告模板生成HTML
                        try:
                            from app.utils.report_templates import generate_comparison_table_html
                            
                            if len(concepts) >= 2:
                                # 转换数据格式以匹配模板期望
                                comparison_items = table_data.get('comparison', [])
                                dimensions = []
                                
                                # 确保至少有一些默认维度
                                if not comparison_items:
                                    comparison_items = [
                                        {'dimension': '定义', 'values': ['详细分析中...', '详细分析中...']},
                                        {'dimension': '特点', 'values': ['详细分析中...', '详细分析中...']},
                                        {'dimension': '风险', 'values': ['详细分析中...', '详细分析中...']},
                                        {'dimension': '适用场景', 'values': ['详细分析中...', '详细分析中...']}
                                    ]
                                
                                for item in comparison_items:
                                    dimension_name = item.get('dimension', '维度')
                                    values = item.get('values', [])
                                    # 确保values有足够的元素
                                    while len(values) < len(concepts):
                                        values.append('-')
                                    dimensions.append({
                                        'name': dimension_name,
                                        'concept1_value': values[0] if len(values) > 0 else '-',
                                        'concept2_value': values[1] if len(values) > 1 else '-'
                                    })
                                
                                recommendations = table_data.get('recommendations', [])
                                if not recommendations:
                                    recommendations = [
                                        {'title': '选择建议', 'description': '请根据自身情况选择合适的产品'}
                                    ]
                                
                                print(f"[DEBUG] 生成HTML报告: concepts={concepts}, dimensions数量={len(dimensions)}")
                                html_report = generate_comparison_table_html(
                                    concept1=concepts[0],
                                    concept2=concepts[1],
                                    comparison_data={
                                        'dimensions': dimensions,
                                        'summary': summary,
                                        'recommendations': recommendations
                                    }
                                )
                                table_data['html_report'] = html_report
                                print(f"[DEBUG] HTML报告生成成功，长度={len(html_report)}")
                            else:
                                print(f"[WARNING] 概念数量不足2个，无法生成对比报告")
                        except Exception as e:
                            print(f"[ERROR] 生成HTML报告失败: {e}")
                            import traceback
                            traceback.print_exc()
                        
                        result = {
                            "conversation_id": conversation.id,
                            "message": message_text,
                            "sources": result_data.get("sources", []),
                            "metadata": {"type": "concept", "mode": "table", "concept_type": "multi"},
                            "output_mode": "table",
                            "concept_type": "multi",
                            "table_data": table_data,
                            "status": "success",
                            "validation": result_data.get("validation")
                        }
                elif output_mode == "graph":
                    # 知识图谱模式
                    graph_data = result_data.get("graph_data", {})
                    analysis_text = result_data.get("analysis", "")
                    
                    result = {
                        "conversation_id": conversation.id,
                        "message": analysis_text,
                        "sources": result_data.get("sources", []),
                        "metadata": {"type": "concept", "mode": "graph", "concept_type": concept_type},
                        "output_mode": "graph",
                        "concept_type": concept_type,
                        "graph_data": graph_data,
                        "status": "success",
                        "validation": result_data.get("validation")
                    }
                else:
                    chart_data = result_data.get("chart_data", {})
                    print(f"[DEBUG] 图表数据: {chart_data}")
                    
                    # 确保chart_data有基本结构
                    if not chart_data or chart_data.get("error"):
                        print(f"[WARNING] 图表数据为空或有错误，使用默认结构")
                        chart_data = {
                            "conceptName": "金融概念",
                            "category": "金融知识",
                            "definition": "正在生成详细分析...",
                            "coreFeatures": [{"title": "核心特征", "description": "分析中..."}],
                            "characteristics": [{"title": "特征", "description": "分析中..."}],
                            "applications": [{"scenario": "应用场景", "description": "分析中..."}],
                            "risks": [{"type": "风险", "level": "medium", "description": "分析中...", "mitigation": "请咨询专业人士"}],
                            "examples": [{"title": "案例", "description": "分析中...", "insight": "分析中..."}]
                        }
                    
                    # 继续处理
                    if True:
                        concept_name = chart_data.get("conceptName", chart_data.get("concept_name", selectedSingleConcept.value if 'selectedSingleConcept' in locals() else "概念"))
                        definition = chart_data.get("definition", "暂无定义")
                        message_text = f"概念可视化分析：{concept_name}\n\n{definition}"
                        
                        # 使用报告模板生成HTML
                        try:
                            from app.utils.report_templates import generate_visual_report_html
                            
                            # 转换 coreFeatures 为 characteristics 格式
                            core_features = chart_data.get('coreFeatures', chart_data.get('core_features', []))
                            characteristics = []
                            for feature in core_features:
                                if isinstance(feature, dict):
                                    characteristics.append({
                                        'title': feature.get('title', '特征'),
                                        'description': feature.get('description', '描述')
                                    })
                            
                            # 如果没有 coreFeatures，尝试使用 characteristics
                            if not characteristics:
                                characteristics = chart_data.get('characteristics', [])
                            
                            # 确保至少有一些默认数据
                            if not characteristics:
                                characteristics = [
                                    {'title': '核心特征', 'description': '详细分析中...'}
                                ]
                            
                            applications = chart_data.get('applications', [])
                            if not applications:
                                applications = [
                                    {'scenario': '应用场景', 'description': '详细分析中...'}
                                ]
                            
                            risks = chart_data.get('risks', [])
                            if not risks:
                                risks = [
                                    {'type': '风险提示', 'level': 'medium', 'description': '详细分析中...', 'mitigation': '请咨询专业人士'}
                                ]
                            
                            examples = chart_data.get('examples', [])
                            if not examples:
                                examples = [
                                    {'title': '实际案例', 'description': '详细分析中...', 'insight': '请参考专业资料'}
                                ]
                            
                            print(f"[DEBUG] 生成HTML报告: concept={concept_name}, characteristics数量={len(characteristics)}")
                            html_report = generate_visual_report_html(
                                concept=concept_name,
                                analysis_data={
                                    'definition': definition,
                                    'characteristics': characteristics,
                                    'applications': applications,
                                    'risks': risks,
                                    'examples': examples
                                }
                            )
                            chart_data['html_report'] = html_report
                            print(f"[DEBUG] HTML报告生成成功，长度={len(html_report)}")
                        except Exception as e:
                            print(f"[ERROR] 生成HTML报告失败: {e}")
                            import traceback
                            traceback.print_exc()
                        
                        result = {
                            "conversation_id": conversation.id,
                            "message": message_text,
                            "sources": result_data.get("sources", []),
                            "metadata": {"type": "concept", "mode": "visual", "concept_type": "single"},
                            "output_mode": "visual",
                            "concept_type": "single",
                            "chart_data": chart_data,
                            "status": "success",
                            "validation": result_data.get("validation")
                        }
                        
                        # 验证chart_data
                        print(f"[DEBUG] 最终result中的chart_data类型: {type(result['chart_data'])}")
                        print(f"[DEBUG] 最终result中的chart_data: {result['chart_data']}")
                        if isinstance(result['chart_data'], dict):
                            print(f"[DEBUG] chart_data键: {list(result['chart_data'].keys())}")
                        else:
                            print(f"[ERROR] chart_data不是字典类型！")
        
        elif chat_type == "analysis":
            response = analysis_agent.run(message)
            result = {
                "conversation_id": conversation.id,
                "message": response,
                "sources": None,
                "metadata": {"type": "analysis"},
                "output_mode": "text"
            }
        
        else:
            result = {
                "conversation_id": conversation.id,
                "message": "不支持的对话类型",
                "sources": None,
                "metadata": None,
                "output_mode": "text"
            }
        
        ChatService.save_message(
            db, 
            conversation.id, 
            "assistant", 
            result["message"],
            result.get("metadata")
        )
        
        # 自动创建学习记录
        try:
            from app.models.learning import LearningRecord, UserStats
            title = message[:50] + "..." if len(message) > 50 else message
            # 根据 chat_type 确定学习记录类型
            record_type = chat_type if chat_type in ("qa", "concept", "news") else "qa"
            if chat_type == "concept":
                title = f"概念解析：{message[:30]}" if "对比" not in message else f"概念对比：{message[:30]}"
            
            learning_record = LearningRecord(
                user_id=user.id,
                type=record_type,
                title=title,
                content=result["message"][:200] if result.get("message") else "",
                source_id=conversation.id,
                source_type="conversation"
            )
            db.add(learning_record)
            
            # 更新用户统计
            stats = db.query(UserStats).filter(UserStats.user_id == user.id).first()
            if not stats:
                stats = UserStats(user_id=user.id)
                db.add(stats)
            
            if record_type == "qa":
                stats.questions_count += 1
            elif record_type == "concept":
                stats.concept_analysis_count += 1
                stats.concepts_mastered += 1
            elif record_type == "news":
                stats.news_analysis_count += 1
            
            # 增加学习时长（每次对话约0.1小时）
            stats.study_hours = (stats.study_hours or 0) + 0.1
            
            db.commit()
            print(f"[DEBUG] 学习记录已创建: type={record_type}, title={title}")
        except Exception as e:
            print(f"[WARNING] 创建学习记录失败: {e}")
        
        return result
    
    @staticmethod
    async def process_chat_stream(db: Session, user: User, message: str, conversation_id: Optional[int], chat_type: str) -> AsyncGenerator:
        """处理聊天消息（不使用RAG，流式输出）"""
        if conversation_id:
            conversation = ChatService.get_conversation(db, conversation_id, user)
            if not conversation:
                conversation = ChatService.create_conversation(db, user, chat_type)
        else:
            conversation = ChatService.create_conversation(db, user, chat_type)
        
        ChatService.save_message(db, conversation.id, "user", message)
        
        yield {
            "type": "start",
            "conversation_id": conversation.id,
            "chat_type": chat_type
        }
        
        try:
            llm = llm_service.get_llm()
            full_response = ""
            
            system_prompt = "你是一个专业的金融知识科普助手。请用通俗易懂的语言回答用户的问题。回答要求：不要使用任何Markdown格式符号（如#、*、**、-列表等），使用纯文本格式，用换行分段。需要列举时用1. 2. 3.编号，需要强调时用「」括起来。像给朋友讲课一样，亲切自然，多用类比和例子。"
            
            from langchain_core.messages import HumanMessage, SystemMessage
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=message)
            ]
            
            async for chunk in llm.astream(messages):
                if chunk.content:
                    full_response += chunk.content
                    yield {
                        "type": "token",
                        "content": chunk.content
                    }

            ChatService.save_message(db, conversation.id, "assistant", full_response)

            # 自动创建学习记录（流式模式）
            try:
                from app.models.learning import LearningRecord, UserStats
                title = message[:50] + "..." if len(message) > 50 else message
                record_type = chat_type if chat_type in ("qa", "concept", "news") else "qa"
                if chat_type == "concept":
                    title = f"概念解析：{message[:30]}" if "对比" not in message else f"概念对比：{message[:30]}"
                
                learning_record = LearningRecord(
                    user_id=user.id,
                    type=record_type,
                    title=title,
                    content=full_response[:200] if full_response else "",
                    source_id=conversation.id,
                    source_type="conversation"
                )
                db.add(learning_record)
                
                # 更新用户统计
                stats = db.query(UserStats).filter(UserStats.user_id == user.id).first()
                if not stats:
                    stats = UserStats(user_id=user.id)
                    db.add(stats)
                
                if record_type == "qa":
                    stats.questions_count += 1
                elif record_type == "concept":
                    stats.concept_analysis_count += 1
                    stats.concepts_mastered += 1
                elif record_type == "news":
                    stats.news_analysis_count += 1
                
                stats.study_hours = (stats.study_hours or 0) + 0.1
                
                db.commit()
                print(f"[DEBUG] 流式学习记录已创建: type={record_type}, title={title}")
            except Exception as e:
                print(f"[WARNING] 创建流式学习记录失败: {e}")

            yield {
                "type": "end",
                "conversation_id": conversation.id,
                "message": full_response,
                "output_mode": "text",
                "status": "success"
            }
        
        except Exception as e:
            yield {
                "type": "error",
                "message": f"处理失败：{str(e)}"
            }
    
    @staticmethod
    def get_user_conversations(db: Session, user: User):
        """获取用户的所有对话"""
        conversations = db.query(Conversation).filter(
            Conversation.user_id == user.id
        ).order_by(Conversation.updated_at.desc()).all()
        return conversations

    @staticmethod
    def delete_conversation(db: Session, conversation_id: int):
        """删除对话及其所有消息"""
        conversation = db.query(Conversation).filter(
            Conversation.id == conversation_id
        ).first()
        if conversation:
            db.delete(conversation)
            db.commit()
