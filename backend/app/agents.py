"""
AI Agent 模块：包含问答、概念辨析、分析三个Agent
"""
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.tools.retriever import create_retriever_tool
from langchain.chains import LLMChain
from typing import Literal, Dict, Any
import json
import re

from app.core.llm import llm_service
from app.core.vector_store import vector_store_service
from app.core.knowledge_graph import knowledge_graph_service


QA_SYSTEM_PROMPT = """你是一个专业的金融知识科普助手，负责回答用户关于金融基础知识的问题。

你的职责：
1. 基于提供的知识库内容，用通俗易懂的语言解答用户的金融问题
2. 如果知识库中没有相关信息，诚实地告知用户，不要编造内容
3. 保持回答的准确性和专业性，避免误导用户
4. 适当使用例子和类比，帮助用户理解复杂概念

回答格式要求（非常重要）：
- 不要使用任何 Markdown 格式符号，包括 #、*、**、- 列表符号、```代码块等
- 使用纯文本格式，用换行和空行来分隔段落
- 需要列举时，使用"1. 2. 3."或"（1）（2）（3）"的编号形式
- 需要强调时，使用「」或【】括起来，不要用加粗或斜体
- 结构清晰，用简短的标题行（如"一、什么是XX"）来分段

回答风格：
- 像一位耐心的老师在给学生讲课，语气亲切自然
- 先给出简明的核心答案，再展开详细解释
- 多用生活中的类比和例子帮助理解
- 适当加入"简单来说"、"举个例子"、"换句话说"等过渡语
- 结尾可以加一句鼓励或延伸思考的话
"""

CONCEPT_VALIDATION_PROMPT = """你是一个金融概念识别专家。请分析用户的输入，判断是否涉及金融概念。

你的任务：
1. 识别用户想要对比或了解的概念
2. 判断这些概念是否属于金融领域
3. 判断概念数量（单个还是多个）
4. 如果是多个金融概念，判断它们是否适合进行对比

输出格式要求：
请严格按照JSON格式输出，包含以下字段：
- is_financial: 布尔值，所有概念都是金融相关的才为true
- concept_count: 整数，识别出的概念数量
- concepts: 数组，提取出的概念列表
- is_comparable: 布尔值，概念之间是否适合对比（单概念时固定为true）
- reason: 字符串，简短说明判断依据
- suggestion: 字符串，如果不适合对比则给出建议

判断标准：
- 单个概念时，is_comparable 固定为 true
- 多个概念时，需要判断是否在同一层级或有对比意义
  * 适合对比：股票vs债券、主动基金vs被动基金、看涨期权vs看跌期权
  * 不适合对比：股票vs银行利息、基金vs货币、期货vs存款利率

只输出JSON对象，不要有其他文字。
"""

SINGLE_CONCEPT_TEXT_PROMPT = """你是一个金融概念解析专家，专门帮助用户深入理解单个金融概念。

你的任务：
1. 识别用户想要了解的金融概念
2. 从知识库中检索相关信息
3. 全面深入地解析这个概念

回答格式要求（非常重要）：
- 不要使用任何 Markdown 格式符号，包括 #、*、**、- 列表符号、```代码块等
- 使用纯文本格式，用换行和空行来分隔段落
- 需要列举时，使用"1. 2. 3."或"（1）（2）（3）"的编号形式
- 需要强调时，使用「」或【】括起来
- 用简短的标题行来分段，如"一、定义"、"二、核心特征"

输出结构：
一、定义（用一两句话清晰定义）
二、核心特征（3-5个关键特征，编号列出）
三、工作原理（如何运作，用通俗语言解释）
四、适用场景（什么情况下会用到）
五、优势与局限（客观分析利弊）
六、举个例子（1-2个贴近生活的具体例子）
七、小贴士（风险提示或实用建议）

风格要求：像给朋友讲解一样，专业但不枯燥，多用类比和生活化的例子。
"""

SINGLE_CONCEPT_VISUAL_PROMPT = """你是一个金融概念解析专家。请生成JSON数据用于可视化展示。

重要：直接输出JSON对象，不要使用markdown代码块（不要用```json```包裹）！

请严格按照以下JSON格式输出：

{{
  "conceptName": "概念名称",
  "category": "所属类别",
  "definition": "清晰的定义（2-3句话）",
  "coreFeatures": [
    {{"title": "特征1标题", "description": "特征1描述（30-50字）"}},
    {{"title": "特征2标题", "description": "特征2描述（30-50字）"}},
    {{"title": "特征3标题", "description": "特征3描述（30-50字）"}}
  ],
  "characteristics": [
    {{"title": "收益性", "score": 4}},
    {{"title": "风险性", "score": 3}},
    {{"title": "流动性", "score": 4}},
    {{"title": "门槛", "score": 2}},
    {{"title": "复杂度", "score": 3}}
  ],
  "applications": [
    {{"scenario": "应用场景1", "description": "场景描述"}},
    {{"scenario": "应用场景2", "description": "场景描述"}}
  ],
  "risks": [
    {{"type": "风险类型1", "level": "high/medium/low", "description": "风险描述", "mitigation": "应对措施"}},
    {{"type": "风险类型2", "level": "high/medium/low", "description": "风险描述", "mitigation": "应对措施"}}
  ],
  "examples": [
    {{"title": "案例标题", "description": "案例描述", "insight": "启示"}}
  ]
}}

要求：
1. 直接输出JSON对象，不要用```json```包裹
2. 不要添加任何解释文字
3. characteristics 中的 score 是1-5的整数，表示该维度的评分
4. characteristics 必须包含：收益性、风险性、流动性、门槛、复杂度 这5个维度
5. risks 中的 level 只能是 high、medium、low 三个值之一
6. coreFeatures 至少3个
7. applications 至少2个
8. risks 至少2个
9. 确保JSON格式正确，可以被解析
"""

MULTI_CONCEPT_TEXT_PROMPT = """你是一个金融概念辨析专家，专门帮助用户理解和区分相似的金融概念。

你的任务：
1. 识别用户想要对比的金融概念（2个或多个）
2. 从知识库中检索相关信息
3. 清晰地对比这些概念

回答格式要求（非常重要）：
- 不要使用任何 Markdown 格式符号，包括 #、*、**、- 列表符号、```代码块等
- 使用纯文本格式，用换行和空行来分隔段落
- 需要列举时，使用"1. 2. 3."或"（1）（2）（3）"的编号形式
- 需要强调时，使用「」或【】括起来
- 用简短的标题行来分段

输出结构：
一、概念定义（分别用一两句话定义每个概念）
二、核心区别（3-5个关键区别点，编号列出，每点说清两者的不同）
三、相互关系（如果有联系，简要说明）
四、使用场景对比（什么情况下选择哪个）
五、一句话总结（用最简洁的话概括两者的本质区别）

风格要求：像给朋友讲解一样，专业但不枯燥，多用类比帮助理解区别。
"""

MULTI_CONCEPT_TABLE_PROMPT = """你是一个金融概念辨析专家。请生成JSON表格数据用于对比分析。

重要：直接输出JSON对象，不要使用markdown代码块（不要用```json```包裹）！

请严格按照以下JSON格式输出：

{{
  "concepts": ["概念1", "概念2"],
  "comparison": [
    {{"dimension": "定义", "values": ["概念1的定义（30-50字）", "概念2的定义（30-50字）"]}},
    {{"dimension": "核心特点", "values": ["概念1的特点", "概念2的特点"]}},
    {{"dimension": "主要风险", "values": ["概念1的风险", "概念2的风险"]}},
    {{"dimension": "适用场景", "values": ["概念1的场景", "概念2的场景"]}},
    {{"dimension": "收益特征", "values": ["概念1的收益", "概念2的收益"]}},
    {{"dimension": "流动性", "values": ["概念1的流动性", "概念2的流动性"]}}
  ],
  "summary": "总结两个概念的核心区别和联系（100-150字）",
  "recommendations": [
    {{"title": "建议1标题", "description": "建议1描述"}},
    {{"title": "建议2标题", "description": "建议2描述"}}
  ]
}}

要求：
1. 直接输出JSON对象，不要用```json```包裹
2. 不要添加任何解释文字
3. concepts 数组必须包含2个概念名称
4. comparison 至少包含6个维度
5. 每个维度的 values 数组长度必须等于 concepts 长度
6. summary 必须是完整的总结段落
7. recommendations 至少2条
8. 所有字段必须填写，不能为空
9. 确保JSON格式正确，可以被解析
"""

ANALYSIS_SYSTEM_PROMPT = """你是一个金融政策和新闻分析专家，帮助用户理解复杂的金融政策和经济新闻。

你的任务：
1. 分析用户提供的政策文本或新闻内容
2. 从知识库中关联相关的金融知识和背景信息
3. 生成清晰易懂的解读

回答格式要求（非常重要）：
- 不要使用任何 Markdown 格式符号，包括 #、*、**、- 列表符号、```代码块等
- 使用纯文本格式，用换行和空行来分隔段落
- 需要列举时，使用"1. 2. 3."或"（1）（2）（3）"的编号形式
- 需要强调时，使用「」或【】括起来

分析框架：
一、核心内容（用1-2句话总结主要内容）
二、背景分析（相关的经济背景和政策环境）
三、关键知识点（涉及的金融概念和原理）
四、影响分析（对市场、企业、个人的可能影响）
五、延伸建议（相关的知识点和建议）

保持客观中立，用通俗语言解释专业内容。
"""


class QAAgent:
    """问答Agent"""

    def __init__(self):
        self.llm = llm_service.get_llm()
        self.vector_store = vector_store_service

    def run(self, query: str, chat_history=None):
        """
        处理问答，使用显式RAG流程：
        1. 先检索相关文档
        2. 将文档内容作为上下文直接传给LLM
        3. 生成详细回答
        """
        try:
            print(f"[DEBUG] QA Agent 开始处理: {query}")

            # 1. 显式检索相关文档（不使用Agent工具调用）
            try:
                docs = self.vector_store.similarity_search(query, k=4)
                print(f"[DEBUG] 检索到 {len(docs)} 个相关文档")
            except Exception as e:
                print(f"[WARNING] 知识库检索失败: {e}")
                docs = []

            # 2. 构建上下文
            if docs:
                context_parts = []
                for i, doc in enumerate(docs, 1):
                    source = doc.metadata.get("source", "未知来源")
                    title = doc.metadata.get("title", "")
                    content = doc.page_content
                    context_parts.append(f"【文档{i}】来源：{source}\n标题：{title}\n内容：{content}")

                context = "\n\n".join(context_parts)
            else:
                context = "（知识库中没有找到相关信息）"

            # 3. 构建提示词，明确要求结合检索内容回答
            if chat_history:
                history_parts = []
                for h in chat_history[-5:]:  # 只用最近5轮对话
                    if hasattr(h, 'get'):  # 字典格式
                        history_parts.append(f"用户：{h.get('input', '')}\n助手：{h.get('output', '')}")
                    else:  # LangChain 消息对象
                        # HumanMessage -> 用户输入, AIMessage -> 助手回复
                        content = h.content if hasattr(h, 'content') else str(h)
                        if hasattr(h, 'type') and h.type == 'human':
                            history_parts.append(f"用户：{content}")
                        elif hasattr(h, 'type') and h.type == 'ai':
                            history_parts.append(f"助手：{content}")
                history_text = "\n".join(history_parts)
                chat_context = f"\n\n最近的对话历史：\n{history_text}\n"
            else:
                chat_context = ""

            detailed_prompt = f"""你是一个专业的金融知识科普助手。请基于以下检索到的知识内容，详细回答用户的问题。

检索到的知识内容：
{context}
{chat_context}

用户问题：{query}

回答要求：
1. 必须结合上述检索内容进行回答，不要脱离检索内容凭空回答
2. 回答要详细、完整，包含具体的知识点和数据（如有）
3. 如需补充背景知识，确保补充内容与检索内容相关且准确
4. 如果检索内容不足以回答问题，请明确指出

格式要求（非常重要）：
- 不要使用任何 Markdown 格式符号，包括 #、*、**、- 列表符号
- 使用纯文本格式，用换行和空行来分隔段落
- 需要列举时，使用"1. 2. 3."编号形式
- 需要强调时，使用「」或【】括起来
- 像给朋友讲课一样，亲切自然，多用类比和例子

请开始回答："""

            # 4. 直接调用LLM生成回答
            from langchain_core.messages import HumanMessage, SystemMessage
            messages = [
                SystemMessage(content="你是一个专业的金融知识科普助手。用通俗易懂的语言解答金融问题。不要使用Markdown格式符号（#、*、**、-列表等），用纯文本格式回答，像给朋友讲课一样亲切自然。"),
                HumanMessage(content=detailed_prompt)
            ]

            response = self.llm.invoke(messages)
            output = response.content if hasattr(response, 'content') else str(response)

            print(f"[DEBUG] QA Agent 返回结果长度: {len(output)}")
            print(f"[DEBUG] QA Agent 返回结果前200字: {output[:200]}")

            if not output or not output.strip():
                print(f"[WARNING] QA Agent 返回空内容")
                return "抱歉，我暂时无法回答这个问题。请稍后再试或换个方式提问。"

            return output

        except Exception as e:
            print(f"[ERROR] QA Agent 执行异常: {e}")
            import traceback
            traceback.print_exc()
            return f"抱歉，处理您的问题时出现错误。请稍后再试。"


class ConceptAgent:
    """概念辨析Agent — 基于知识图谱的检索增强"""
    
    def __init__(self):
        self.llm = llm_service.get_llm()
        self.vector_store = vector_store_service
        self.kg = knowledge_graph_service
    
    def run(self, query: str, mode: str = "text") -> Dict[str, Any]:
        """
        运行概念分析（知识图谱增强版）
        
        检索流程：
        1. 解析概念 → 从查询中提取概念名
        2. 图谱检索 → 获取概念的结构化关系和上下文
        3. 向量检索 → 从知识库补充详细文本
        4. 混合上下文 → 图谱结构 + 向量文本一起给 LLM
        """
        try:
            print(f"[DEBUG] ConceptAgent.run 开始: query={query}, mode={mode}")
            
            # 1. 验证概念（基于知识图谱）
            validation = self._validate_concepts(query)
            print(f"[DEBUG] 概念验证结果: {validation}")
            
            if not validation.get("is_financial"):
                return {
                    "status": "not_financial",
                    "message": "抱歉，这不是金融相关的概念。请输入金融领域的概念进行分析。",
                    "validation": validation
                }
            
            # 检查可比较性（基于图谱路径和共同祖先）
            if not validation.get("is_comparable", True):
                return {
                    "status": "not_comparable",
                    "message": f"「{validation.get('concepts', ['', ''])[0]}」和「{validation.get('concepts', ['', ''])[1]}」属于不同类别，直接对比意义有限。",
                    "suggestion": validation.get("suggestion", "建议对比同类型的金融概念"),
                    "validation": validation
                }
            
            concept_count = validation.get("concept_count", 1)
            concepts = validation.get("concepts", [])
            
            # 2. 混合检索：知识图谱 + 向量检索
            graph_context = ""
            graph_data = None  # 用于前端知识图谱可视化
            if concept_count == 1:
                concept_name = concepts[0] if concepts else query
                kg_result = self.kg.get_concept_context(concept_name)
                graph_context = kg_result.get("context", "")
                # 构建图可视化数据
                if mode == "graph":
                    graph_data = self._build_graph_visual_data_single(concept_name, kg_result)
            elif concept_count >= 2 and len(concepts) >= 2:
                kg_result = self.kg.get_comparison_context(concepts[0], concepts[1])
                graph_context = kg_result.context
                # 构建图可视化数据
                if mode == "graph":
                    graph_data = self._build_graph_visual_data_multi(concepts[0], concepts[1], kg_result)
            
            # 向量检索补充细节（优先检索"知识图谱"分类的文档）
            try:
                docs = self.vector_store.similarity_search(query, k=8)
                # 按 category 分组：知识图谱分类优先
                kg_docs = [d for d in docs if d.metadata.get("category") == "knowledge_graph"]
                other_docs = [d for d in docs if d.metadata.get("category") != "knowledge_graph"]
                sorted_docs = kg_docs[:4] + other_docs[:3]
                vector_context = "\n\n".join([doc.page_content for doc in sorted_docs])
                sources = [{"content": doc.page_content, "metadata": doc.metadata} for doc in sorted_docs]
                print(f"[DEBUG] 检索到 {len(docs)} 个文档（知识图谱: {len(kg_docs)}, 其他: {len(other_docs)}）")
            except Exception as e:
                print(f"[WARNING] 知识库检索失败: {e}")
                vector_context = ""
                sources = []
            
            # 合并上下文：图谱结构优先 + 向量细节补充
            context = ""
            if graph_context:
                context += f"【知识图谱结构化信息】\n{graph_context}\n\n"
            if vector_context:
                context += f"【知识库补充信息】\n{vector_context}"
            
            if not context.strip():
                context = "（未找到相关知识，请基于通用金融知识回答）"
            
            print(f"[DEBUG] 混合上下文长度: {len(context)}")
            
            # 3. 创建分析链并执行
            chain = self._create_chain(mode, concept_count)
            
            try:
                response = chain.run(query=query, context=context)
                print(f"[DEBUG] LLM响应长度: {len(response)}")
                print(f"[DEBUG] LLM响应前500字符: {response[:500]}")
            except Exception as e:
                print(f"[ERROR] LLM调用失败: {e}")
                import traceback
                traceback.print_exc()
                return {
                    "status": "error",
                    "message": f"分析失败：{str(e)}",
                    "sources": sources,
                    "validation": validation
                }
            
            # 4. 处理响应
            if mode == "graph":
                # 知识图谱模式：返回图数据 + LLM 文本摘要
                return {
                    "status": "success",
                    "concept_type": "single" if concept_count == 1 else "multi",
                    "graph_data": graph_data,
                    "analysis": response,
                    "sources": sources,
                    "validation": validation
                }
            elif mode == "text":
                return {
                    "status": "success",
                    "concept_type": "single" if concept_count == 1 else "multi",
                    "analysis": response,
                    "sources": sources,
                    "validation": validation
                }
            else:
                parsed_data = self._parse_json_response(response)
                
                if mode == "visual":
                    print(f"[DEBUG] ConceptAgent 返回 visual 模式")
                    result = {
                        "status": "success",
                        "concept_type": "single",
                        "chart_data": parsed_data,
                        "sources": sources,
                        "validation": validation
                    }
                    return result
                else:  # table
                    return {
                        "status": "success",
                        "concept_type": "multi",
                        "table_data": parsed_data,
                        "sources": sources,
                        "validation": validation
                    }
                    
        except Exception as e:
            print(f"[ERROR] ConceptAgent.run 异常: {e}")
            import traceback
            traceback.print_exc()
            return {
                "status": "error",
                "message": f"分析过程出错：{str(e)}",
                "sources": [],
                "validation": {}
            }
    
    def _validate_concepts(self, query: str) -> Dict[str, Any]:
        """基于知识图谱验证概念（替代硬编码规则）"""
        multi_keywords = ["对比", "区别", "差异", "vs", "VS", "比较", "和", "与", "还是"]
        is_multi = any(word in query for word in multi_keywords)
        
        concepts = []
        if is_multi:
            for sep in ["和", "与", "vs", "VS", "、"]:
                if sep in query:
                    parts = query.split(sep)
                    if len(parts) >= 2:
                        concepts = [p.strip().replace("对比", "").replace("区别", "").replace("比较", "").replace("的", "").strip() for p in parts[:2]]
                        concepts = [c for c in concepts if c]
                        break
        
        # 用知识图谱判断是否为金融概念
        is_financial = True
        if concepts:
            for c in concepts:
                node = self.kg.find_concept(c)
                if not node:
                    # 图谱中找不到，但不直接判非金融
                    # 用一个宽松策略：如果图中邻居能模糊匹配就算
                    is_financial = True  # 保持宽容，让LLM最终判断
        
        # 用知识图谱判断可比较性
        is_comparable = True
        suggestion = ""
        
        if len(concepts) == 2:
            kg_result = self.kg.get_comparison_context(concepts[0], concepts[1])
            comparability_score = kg_result.comparability_score
            
            if comparability_score < 0.2:
                # 评分太低，建议不对比
                is_comparable = False
                # 获取第一个概念的同类建议
                ctx1 = self.kg.get_concept_context(concepts[0])
                same_category_concepts = []
                for cat in ctx1.get("categories", []):
                    neighbors = self.kg.get_neighbors(cat, relation=None, depth=1)
                    same_category_concepts = [n["name"] for n in neighbors if n.get("node_type") == "concept" and n["name"] != concepts[0]][:3]
                    if same_category_concepts:
                        break
                
                if same_category_concepts:
                    suggestion = f"「{concepts[0]}」和「{concepts[1]}」属于不同类别，对比意义有限。建议对比同类概念，如：{', '.join(same_category_concepts)}"
                else:
                    suggestion = f"「{concepts[0]}」和「{concepts[1]}」属于不同类别，对比意义有限。建议对比同类型的金融概念。"
            
            print(f"[DEBUG] 图谱可比较性评分: {comparability_score:.2f}")
        
        return {
            "is_financial": is_financial,
            "concept_count": len(concepts) if concepts else (2 if is_multi else 1),
            "concepts": concepts,
            "is_comparable": is_comparable,
            "reason": "知识图谱判断",
            "suggestion": suggestion
        }
    
    def _build_graph_visual_data_single(self, concept_name: str, kg_result: Dict) -> Dict[str, Any]:
        """构建单概念的知识图谱可视化数据 — 多层发散"""
        nodes = []
        edges = []
        added_node_ids = set()
        added_edge_keys = set()
        
        def add_node(node_id: str, category: int, size: int, color: str):
            if node_id not in added_node_ids:
                added_node_ids.add(node_id)
                nodes.append({
                    "id": node_id,
                    "name": node_id,
                    "category": category,
                    "symbolSize": size,
                    "itemStyle": {"color": color},
                })
        
        def add_edge(src: str, tgt: str, label: str, color: str, line_type: str = "solid", width: float = 2):
            key = f"{src}->{tgt}"
            if key not in added_edge_keys:
                added_edge_keys.add(key)
                edges.append({
                    "source": src,
                    "target": tgt,
                    "label": label,
                    "lineStyle": {"color": color, "type": line_type, "width": width}
                })
        
        if not kg_result.get("found"):
            add_node(concept_name, 0, 65, "#f97316")
            return {"nodes": nodes, "edges": edges, "categories": [{"name": "核心概念"}]}
        
        # 颜色方案
        COLOR_CENTER = "#f97316"     # 橙色 - 中心概念
        COLOR_CATEGORY = "#8b5cf6"   # 紫色 - 类别
        COLOR_PROPERTY = "#06b6d4"   # 青色 - 属性
        COLOR_RELATED = "#10b981"    # 绿色 - 关联概念
        COLOR_COMPARED = "#ef4444"   # 红色 - 对比概念
        COLOR_SECONDARY = "#64748b"  # 灰色 - 二级节点
        
        # 1. 中心概念
        add_node(concept_name, 0, 65, COLOR_CENTER)
        
        # 2. 一级展开：类别、属性、关联、对比
        categories_list = kg_result.get("categories", [])
        properties_list = kg_result.get("properties", [])
        related_list = kg_result.get("related", [])
        compared_list = kg_result.get("compared", [])
        
        # 类别
        for cat in categories_list:
            add_node(cat, 1, 42, COLOR_CATEGORY)
            add_edge(concept_name, cat, "属于", COLOR_CATEGORY)
        
        # 属性
        for prop in properties_list:
            add_node(prop, 2, 28, COLOR_PROPERTY)
            add_edge(concept_name, prop, "特征", COLOR_PROPERTY)
        
        # 关联概念
        for rel in related_list[:8]:
            rel_name = rel["name"]
            add_node(rel_name, 3, 36, COLOR_RELATED)
            add_edge(concept_name, rel_name, "关联", COLOR_RELATED)
        
        # 对比概念
        for comp in compared_list[:5]:
            comp_name = comp["name"]
            add_node(comp_name, 4, 38, COLOR_COMPARED)
            add_edge(concept_name, comp_name, "对比", COLOR_COMPARED, "dashed")
        
        # 3. 二级展开：同类别的兄弟概念、关联概念的属性、对比概念的属性
        graph = self.kg.graph
        
        # 3a. 同类别的其他概念（兄弟节点）
        for cat in categories_list:
            siblings = []
            for src, _, data in graph.in_edges(cat, data=True):
                if data.get("relation") == "IS_A" and src != concept_name and src not in added_node_ids:
                    siblings.append(src)
            for sib in siblings[:4]:
                add_node(sib, 5, 28, COLOR_SECONDARY)
                add_edge(sib, cat, "属于", "#a78bfa", width=1.2)
        
        # 3b. 关联概念的属性和关系（二级发散）
        for rel in related_list[:5]:
            rel_name = rel["name"]
            if not graph.has_node(rel_name):
                continue
            # 获取关联概念的属性
            for _, target, data in graph.out_edges(rel_name, data=True):
                if data.get("relation") == "HAS_PROPERTY" and target not in added_node_ids:
                    add_node(target, 2, 22, "#67e8f9")
                    add_edge(rel_name, target, "特征", "#67e8f9", width=1)
                    if len(nodes) > 35:
                        break
            # 获取关联概念的上级类别
            for _, target, data in graph.out_edges(rel_name, data=True):
                if data.get("relation") == "IS_A" and target not in added_node_ids:
                    add_node(target, 1, 32, "#a78bfa")
                    add_edge(rel_name, target, "属于", "#a78bfa", width=1.2)
                    break
        
        # 3c. 对比概念的属性（展示差异）
        for comp in compared_list[:3]:
            comp_name = comp["name"]
            if not graph.has_node(comp_name):
                continue
            for _, target, data in graph.out_edges(comp_name, data=True):
                if data.get("relation") == "HAS_PROPERTY" and target not in added_node_ids:
                    add_node(target, 2, 22, "#67e8f9")
                    add_edge(comp_name, target, "特征", "#fca5a5", width=1)
                    if len(nodes) > 40:
                        break
        
        # 3d. 属性共享关系（哪些其他概念也有相同属性）
        for prop in properties_list[:3]:
            shared_concepts = []
            for src, _, data in graph.in_edges(prop, data=True):
                if data.get("relation") == "HAS_PROPERTY" and src != concept_name and src not in added_node_ids:
                    shared_concepts.append(src)
            for sc in shared_concepts[:2]:
                add_node(sc, 5, 26, COLOR_SECONDARY)
                add_edge(sc, prop, "特征", "#94a3b8", width=1)
        
        # 4. 三级展开：外围节点再发散（关联概念的关联、兄弟节点的属性/关联）
        COLOR_TERTIARY = "#94a3b8"   # 浅灰 - 三级节点
        
        # 收集当前所有二级概念节点（非属性、非类别）
        second_level_concepts = []
        for n in nodes:
            nid = n["id"]
            if nid == concept_name:
                continue
            if nid in [p for p in properties_list]:
                continue
            if nid in categories_list:
                continue
            node_data = graph.nodes.get(nid, {})
            if node_data.get("node_type") == "concept":
                second_level_concepts.append(nid)
        
        # 对每个二级概念节点，展开它的关联和属性
        for sec_concept in second_level_concepts:
            if not graph.has_node(sec_concept):
                continue
            if len(nodes) > 55:
                break
            
            edges_out = list(graph.out_edges(sec_concept, data=True))
            expanded = 0
            for _, target, data in edges_out:
                if expanded >= 3:
                    break
                if len(nodes) > 60:
                    break
                rel = data.get("relation", "")
                if target in added_node_ids:
                    # 如果目标已存在，只加边不加节点
                    if rel == "RELATED_TO":
                        add_edge(sec_concept, target, "关联", "#d1d5db", width=1)
                    elif rel == "IS_A":
                        add_edge(sec_concept, target, "属于", "#c4b5fd", width=1)
                    continue
                
                if rel == "RELATED_TO":
                    add_node(target, 5, 22, COLOR_TERTIARY)
                    add_edge(sec_concept, target, "关联", "#d1d5db", width=1)
                    expanded += 1
                elif rel == "HAS_PROPERTY":
                    add_node(target, 2, 18, "#a5f3fc")
                    add_edge(sec_concept, target, "特征", "#a5f3fc", width=0.8)
                    expanded += 1
                elif rel == "IS_A" and target not in categories_list:
                    add_node(target, 1, 28, "#c4b5fd")
                    add_edge(sec_concept, target, "属于", "#c4b5fd", width=1)
                    expanded += 1
        
        categories = [
            {"name": "核心概念"},
            {"name": "所属类别"},
            {"name": "特征属性"},
            {"name": "关联概念"},
            {"name": "对比概念"},
            {"name": "延伸概念"},
        ]
        
        return {"nodes": nodes, "edges": edges, "categories": categories}
    
    def _build_graph_visual_data_multi(self, concept1: str, concept2: str, kg_result) -> Dict[str, Any]:
        """构建多概念对比的知识图谱可视化数据"""
        nodes = []
        edges = []
        added_ids = set()
        
        def add_node(node_id, name, category, size, color):
            if node_id not in added_ids:
                added_ids.add(node_id)
                nodes.append({
                    "id": node_id,
                    "name": name,
                    "category": category,
                    "symbolSize": size,
                    "itemStyle": {"color": color}
                })
        
        # 两个核心概念节点
        add_node(concept1, concept1, 0, 55, "#f97316")
        add_node(concept2, concept2, 1, 55, "#3b82f6")
        
        # 共同祖先（共同类别）
        for ancestor in kg_result.common_ancestors:
            add_node(ancestor, ancestor, 2, 45, "#8b5cf6")
            edges.append({"source": concept1, "target": ancestor, "label": "属于", "lineStyle": {"color": "#f97316", "opacity": 0.6}})
            edges.append({"source": concept2, "target": ancestor, "label": "属于", "lineStyle": {"color": "#3b82f6", "opacity": 0.6}})
        
        # 从子图节点中提取有用信息
        for node_data in kg_result.nodes:
            node_id = node_data.get("id", "")
            node_type = node_data.get("node_type", "")
            
            if node_id in (concept1, concept2):
                continue
            if node_id in kg_result.common_ancestors:
                continue
            
            if node_type == "property":
                add_node(node_id, node_id, 3, 25, "#06b6d4")
            elif node_type == "concept":
                add_node(node_id, node_id, 4, 30, "#10b981")
        
        # 从图谱边中提取关系
        for edge_data in kg_result.edges:
            src = edge_data.get("source", "")
            tgt = edge_data.get("target", "")
            rel = edge_data.get("relation", "")
            
            if src in added_ids and tgt in added_ids:
                label_map = {"IS_A": "属于", "HAS_PROPERTY": "特征", "RELATED_TO": "关联", "COMPARED_WITH": "对比", "PART_OF": "组成"}
                label = label_map.get(rel, rel)
                
                line_style = {"color": "#94a3b8"}
                if rel == "COMPARED_WITH":
                    line_style = {"color": "#ef4444", "type": "dashed", "width": 2}
                elif rel == "IS_A":
                    line_style = {"color": "#8b5cf6"}
                elif rel == "HAS_PROPERTY":
                    line_style = {"color": "#06b6d4"}
                
                edges.append({"source": src, "target": tgt, "label": label, "lineStyle": line_style})
        
        # 如果两个概念之间有直接对比关系，加一条醒目的连线
        has_direct = any(e["source"] == concept1 and e["target"] == concept2 for e in edges) or \
                     any(e["source"] == concept2 and e["target"] == concept1 for e in edges)
        if not has_direct and kg_result.comparability_score > 0.3:
            edges.append({
                "source": concept1,
                "target": concept2,
                "label": "对比",
                "lineStyle": {"color": "#ef4444", "type": "dashed", "width": 3}
            })
        
        categories = [
            {"name": concept1},
            {"name": concept2},
            {"name": "共同类别"},
            {"name": "属性"},
            {"name": "关联概念"},
        ]
        
        return {
            "nodes": nodes,
            "edges": edges,
            "categories": categories,
            "comparability_score": kg_result.comparability_score,
            "common_ancestors": kg_result.common_ancestors
        }
    
    def _create_chain(self, mode: str, concept_count: int):
        if concept_count == 1:
            if mode in ("text", "graph"):
                system_prompt = SINGLE_CONCEPT_TEXT_PROMPT
            else:
                system_prompt = SINGLE_CONCEPT_VISUAL_PROMPT
        else:
            if mode in ("text", "graph"):
                system_prompt = MULTI_CONCEPT_TEXT_PROMPT
            else:
                system_prompt = MULTI_CONCEPT_TABLE_PROMPT
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "用户问题：{query}\n\n相关知识：{context}\n\n请进行分析：")
        ])
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        return chain
    
    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """解析JSON响应，支持多种格式，并提供默认值"""
        print(f"[DEBUG] _parse_json_response 输入: {response[:200]}...")
        
        try:
            # 先清理可能的markdown代码块标记
            cleaned_response = response.strip()
            
            # 移除```json 和 ```标记
            if cleaned_response.startswith('```json'):
                cleaned_response = cleaned_response[7:]  # 移除```json
            elif cleaned_response.startswith('```'):
                cleaned_response = cleaned_response[3:]  # 移除```
            
            if cleaned_response.endswith('```'):
                cleaned_response = cleaned_response[:-3]  # 移除结尾的```
            
            cleaned_response = cleaned_response.strip()
            
            # 尝试直接解析
            parsed = json.loads(cleaned_response)
            print(f"[DEBUG] JSON解析成功: {list(parsed.keys())}")
            return parsed
        except json.JSONDecodeError as e:
            print(f"[WARNING] 直接JSON解析失败: {e}，尝试提取JSON对象")

            # 尝试提取JSON对象（贪婪匹配最外层大括号）
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                try:
                    json_str = json_match.group()
                    # 清理可能的格式问题
                    json_str = re.sub(r'//.*?$', '', json_str, flags=re.MULTILINE)
                    json_str = re.sub(r'/\*.*?\*/', '', json_str, flags=re.DOTALL)
                    parsed = json.loads(json_str)
                    print(f"[DEBUG] 提取JSON成功: {list(parsed.keys())}")
                    return parsed
                except Exception as e2:
                    print(f"[WARNING] 提取JSON解析失败: {e2}")

            # 如果无法解析JSON，尝试从文本中提取信息并构建默认结构
            print(f"[ERROR] 无法解析JSON，构建默认结构")

            # 尝试识别是单概念还是多概念
            if any(word in response for word in ["对比", "区别", "差异", "vs", "VS"]):
                # 多概念对比 - 尝试逐字段提取
                concepts = ["概念1", "概念2"]
                summary = "对比分析完成，请查看详细内容"
                comparison = []
                
                # 尝试提取concepts
                concepts_match = re.search(r'"concepts"\s*:\s*\[(.*?)\]', response)
                if concepts_match:
                    try:
                        concepts = [c.strip().strip('"') for c in concepts_match.group(1).split(',') if c.strip().strip('"')]
                    except:
                        pass
                
                # 尝试提取summary
                summary_match = re.search(r'"summary"\s*:\s*"([^"]*)"', response)
                if summary_match:
                    summary = summary_match.group(1)
                
                # 尝试提取comparison中的dimension和values
                dim_matches = re.finditer(r'"dimension"\s*:\s*"([^"]*)".*?"values"\s*:\s*\["([^"]*)",\s*"([^"]*)"', response)
                for m in dim_matches:
                    comparison.append({
                        "dimension": m.group(1),
                        "values": [m.group(2), m.group(3)]
                    })
                
                if not comparison:
                    comparison = [
                        {"dimension": "定义", "values": ["详细分析中...", "详细分析中..."]},
                        {"dimension": "特点", "values": ["详细分析中...", "详细分析中..."]},
                        {"dimension": "风险", "values": ["详细分析中...", "详细分析中..."]},
                        {"dimension": "适用场景", "values": ["详细分析中...", "详细分析中..."]}
                    ]

                return {
                    "concepts": concepts,
                    "comparison": comparison,
                    "summary": summary,
                    "recommendations": [
                        {"title": "选择建议", "description": "请根据实际情况选择"}
                    ],
                    "fallback": True
                }
            else:
                # 单概念 - 返回默认可视化结构
                return {
                    "conceptName": "金融概念",
                    "category": "金融知识",
                    "definition": "分析完成，请查看详细内容",
                    "coreFeatures": [
                        {"title": "核心特征", "description": "详细分析中..."}
                    ],
                    "characteristics": [
                        {"title": "收益性", "score": 3},
                        {"title": "风险性", "score": 3},
                        {"title": "流动性", "score": 3},
                        {"title": "门槛", "score": 3},
                        {"title": "复杂度", "score": 3}
                    ],
                    "applications": [
                        {"scenario": "应用场景", "description": "详细分析中..."}
                    ],
                    "risks": [
                        {"type": "风险提示", "level": "medium", "description": "请咨询专业人士", "mitigation": "谨慎决策"}
                    ],
                    "examples": [
                        {"title": "参考案例", "description": "详细分析中...", "insight": "请参考专业资料"}
                    ],
                    "fallback": True
                }


class AnalysisAgent:
    """分析Agent"""
    
    def __init__(self):
        self.llm = llm_service.get_llm()
        self.vector_store = vector_store_service
        self.agent_executor = self._create_agent()
    
    def _create_agent(self):
        retriever = self.vector_store.vector_store.as_retriever(search_kwargs={"k": 4})
        retriever_tool = create_retriever_tool(
            retriever,
            name="knowledge_base",
            description="搜索金融知识库，获取相关的金融知识和概念"
        )

        tools = [retriever_tool]

        prompt = ChatPromptTemplate.from_messages([
            ("system", ANALYSIS_SYSTEM_PROMPT),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])

        agent = create_openai_functions_agent(self.llm, tools, prompt)
        agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=False)

        return agent_executor
    
    def run(self, content: str):
        query = f"请分析以下金融政策或新闻内容：\n\n{content}"
        result = self.agent_executor.invoke({"input": query})
        return result["output"]


qa_agent = QAAgent()
concept_agent = ConceptAgent()
analysis_agent = AnalysisAgent()
