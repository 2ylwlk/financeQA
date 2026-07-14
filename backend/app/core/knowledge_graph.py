"""
金融知识图谱模块

基于 NetworkX 实现轻量级知识图谱，用于概念辨析的检索增强。

节点类型：
- concept: 金融概念（如：股票、债券、基金）
- category: 分类节点（如：投资品种、储蓄工具）
- property: 属性节点（如：高风险、高流动性）

边类型：
- IS_A: 属于关系（股票 IS_A 投资品种）
- HAS_PROPERTY: 具有属性（股票 HAS_PROPERTY 高风险）
- RELATED_TO: 关联关系（股票 RELATED_TO 证券交易所）
- COMPARED_WITH: 常见对比关系（股票 COMPARED_WITH 债券）
- PART_OF: 组成关系（利率 PART_OF 货币政策）
"""

import networkx as nx
import json
import os
from typing import List, Dict, Any, Optional, Tuple, Set
from dataclasses import dataclass, field

from app.config import get_settings

settings = get_settings()

# 知识图谱持久化路径
GRAPH_DB_PATH = os.path.join(os.path.dirname(settings.VECTOR_DB_PATH), "knowledge_graph")
GRAPH_FILE = os.path.join(GRAPH_DB_PATH, "finance_kg.json")


@dataclass
class GraphNode:
    """图节点"""
    id: str
    name: str
    node_type: str  # concept, category, property
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GraphEdge:
    """图边"""
    source: str
    target: str
    relation: str  # IS_A, HAS_PROPERTY, RELATED_TO, COMPARED_WITH, PART_OF
    weight: float = 1.0
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GraphQueryResult:
    """图查询结果"""
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]
    paths: List[List[str]]
    context: str  # 生成的上下文文本
    comparability_score: float  # 可比较性评分 0-1
    common_ancestors: List[str]  # 共同祖先节点


class KnowledgeGraphService:
    """金融知识图谱服务"""

    def __init__(self):
        self.graph = nx.DiGraph()
        self._load_or_create()

    def _load_or_create(self):
        """加载或创建知识图谱"""
        if os.path.exists(GRAPH_FILE):
            try:
                self._load_from_json(GRAPH_FILE)
                print(f"[OK] 知识图谱加载成功: {self.graph.number_of_nodes()} 节点, {self.graph.number_of_edges()} 边")
            except Exception as e:
                print(f"[WARNING] 加载知识图谱失败: {e}，创建新图谱")
                self._build_seed_graph()
                self.save()
        else:
            print("[INFO] 知识图谱不存在，创建种子图谱")
            self._build_seed_graph()
            self.save()

    def _load_from_json(self, path: str):
        """从 JSON 文件加载图"""
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.graph = nx.DiGraph()

        for node in data.get("nodes", []):
            self.graph.add_node(
                node["id"],
                name=node["name"],
                node_type=node["node_type"],
                **node.get("attributes", {})
            )

        for edge in data.get("edges", []):
            self.graph.add_edge(
                edge["source"],
                edge["target"],
                relation=edge["relation"],
                weight=edge.get("weight", 1.0),
                **edge.get("attributes", {})
            )

    def save(self):
        """保存图谱到 JSON"""
        os.makedirs(GRAPH_DB_PATH, exist_ok=True)

        nodes = []
        for node_id, attrs in self.graph.nodes(data=True):
            nodes.append({
                "id": node_id,
                "name": attrs.get("name", node_id),
                "node_type": attrs.get("node_type", "concept"),
                "attributes": {k: v for k, v in attrs.items() if k not in ("name", "node_type")}
            })

        edges = []
        for src, tgt, attrs in self.graph.edges(data=True):
            edges.append({
                "source": src,
                "target": tgt,
                "relation": attrs.get("relation", "RELATED_TO"),
                "weight": attrs.get("weight", 1.0),
                "attributes": {k: v for k, v in attrs.items() if k not in ("relation", "weight")}
            })

        data = {"nodes": nodes, "edges": edges}
        with open(GRAPH_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"[OK] 知识图谱已保存: {len(nodes)} 节点, {len(edges)} 边")


    def _build_seed_graph(self):
        """构建种子知识图谱 — 包含核心金融概念和关系"""
        self.graph = nx.DiGraph()

        # === 分类节点 ===
        categories = {
            "投资品种": {"description": "各类可投资的金融产品"},
            "基金类型": {"description": "基金的各种分类"},
            "储蓄工具": {"description": "低风险储蓄类产品"},
            "财务指标": {"description": "衡量企业财务状况的指标"},
            "银行类型": {"description": "不同类型的银行机构"},
            "保险类型": {"description": "各类保险产品"},
            "货币政策工具": {"description": "央行调控经济的手段"},
            "经济现象": {"description": "宏观经济中的现象"},
            "市场状态": {"description": "证券市场的不同状态"},
            "交易方式": {"description": "证券交易的不同方式"},
            "证券市场": {"description": "不同的证券交易市场"},
            "风险类型": {"description": "投资中面临的各类风险"},
            "收益类型": {"description": "投资收益的不同形式"},
        }

        for cat, attrs in categories.items():
            self.graph.add_node(cat, name=cat, node_type="category", **attrs)

        # === 概念节点与 IS_A 关系 ===
        concept_categories = {
            "投资品种": [
                ("股票", {"definition": "股份公司发行的所有权凭证", "risk": "高", "liquidity": "高", "threshold": "低"}),
                ("债券", {"definition": "发行者向投资者承诺按期付息还本的债务凭证", "risk": "中低", "liquidity": "中", "threshold": "中"}),
                ("基金", {"definition": "集合投资者资金进行专业化管理的投资工具", "risk": "中", "liquidity": "中高", "threshold": "低"}),
                ("期货", {"definition": "标准化合约，约定未来某时间按约定价格买卖标的物", "risk": "高", "liquidity": "高", "threshold": "高"}),
                ("期权", {"definition": "赋予持有人在特定时间以特定价格买卖资产权利的合约", "risk": "高", "liquidity": "中", "threshold": "高"}),
                ("信托", {"definition": "委托人将财产权委托给受托人管理的法律关系", "risk": "中高", "liquidity": "低", "threshold": "高"}),
                ("ETF", {"definition": "交易所交易基金，在交易所上市交易的开放式基金", "risk": "中", "liquidity": "高", "threshold": "低"}),
            ],
            "基金类型": [
                ("股票基金", {"definition": "主要投资于股票市场的基金", "risk": "高", "return_type": "资本增值"}),
                ("债券基金", {"definition": "主要投资于债券市场的基金", "risk": "低", "return_type": "利息收入"}),
                ("货币基金", {"definition": "投资于短期货币工具的基金", "risk": "极低", "return_type": "利息收入"}),
                ("混合基金", {"definition": "同时投资股票和债券的基金", "risk": "中", "return_type": "混合"}),
                ("指数基金", {"definition": "跟踪特定指数的被动管理基金", "risk": "中", "return_type": "指数收益"}),
                ("公募基金", {"definition": "面向公众投资者公开募集的基金", "risk": "中", "threshold": "低"}),
                ("私募基金", {"definition": "面向特定合格投资者非公开募集的基金", "risk": "高", "threshold": "高"}),
                ("主动基金", {"definition": "基金经理主动选股择时的基金", "risk": "中高", "management": "主动"}),
                ("被动基金", {"definition": "跟踪指数被动投资的基金", "risk": "中", "management": "被动"}),
                ("对冲基金", {"definition": "采用对冲策略追求绝对收益的私募基金", "risk": "高", "threshold": "极高"}),
            ],
            "储蓄工具": [
                ("活期存款", {"definition": "随时存取的银行存款", "risk": "极低", "liquidity": "极高", "return": "极低"}),
                ("定期存款", {"definition": "约定期限和利率的银行存款", "risk": "极低", "liquidity": "低", "return": "低"}),
                ("大额存单", {"definition": "面额较大的银行定期存款凭证", "risk": "极低", "liquidity": "中", "return": "中低"}),
            ],
            "财务指标": [
                ("市盈率", {"definition": "股价与每股收益的比率，衡量估值水平", "alias": "PE"}),
                ("市净率", {"definition": "股价与每股净资产的比率", "alias": "PB"}),
                ("ROE", {"definition": "净利润与股东权益的比率，衡量盈利能力", "alias": "净资产收益率"}),
                ("ROA", {"definition": "净利润与总资产的比率", "alias": "总资产收益率"}),
                ("净利率", {"definition": "净利润与营业收入的比率"}),
                ("毛利率", {"definition": "毛利与营业收入的比率"}),
            ],
            "银行类型": [
                ("商业银行", {"definition": "以营利为目的的金融机构，吸收存款发放贷款"}),
                ("投资银行", {"definition": "从事证券承销、并购顾问等业务的金融机构"}),
                ("中央银行", {"definition": "国家的银行，制定货币政策、监管金融体系"}),
                ("政策性银行", {"definition": "执行国家产业政策的银行，如国开行"}),
            ],
            "保险类型": [
                ("人寿保险", {"definition": "以人的寿命为保险标的的保险"}),
                ("财产保险", {"definition": "以财产及相关利益为保险标的的保险"}),
                ("健康保险", {"definition": "以被保险人的身体健康为保险标的的保险"}),
                ("意外保险", {"definition": "以意外伤害为保险标的的保险"}),
            ],
            "货币政策工具": [
                ("降准", {"definition": "降低存款准备金率，释放银行可贷资金", "effect": "宽松"}),
                ("降息", {"definition": "降低基准利率，降低借贷成本", "effect": "宽松"}),
                ("加息", {"definition": "提高基准利率，抑制通胀", "effect": "紧缩"}),
                ("量化宽松", {"definition": "央行通过购买资产向市场注入流动性", "effect": "宽松", "alias": "QE"}),
                ("缩表", {"definition": "央行减少资产负债表规模，回收流动性", "effect": "紧缩"}),
            ],
            "经济现象": [
                ("通货膨胀", {"definition": "物价持续上涨，货币购买力下降的经济现象"}),
                ("通货紧缩", {"definition": "物价持续下跌，经济萎缩的现象"}),
                ("滞胀", {"definition": "经济停滞与通货膨胀并存的现象"}),
            ],
            "市场状态": [
                ("牛市", {"definition": "股票市场持续上涨的状态", "sentiment": "乐观"}),
                ("熊市", {"definition": "股票市场持续下跌的状态", "sentiment": "悲观"}),
                ("震荡市", {"definition": "股票市场在一定范围内波动的状态", "sentiment": "犹豫"}),
            ],
            "交易方式": [
                ("融资", {"definition": "借入资金买入证券，看多操作", "direction": "做多"}),
                ("融券", {"definition": "借入证券卖出，看空操作", "direction": "做空"}),
                ("做多", {"definition": "买入资产等待升值获利"}),
                ("做空", {"definition": "借入资产卖出等待贬值后买回获利"}),
                ("杠杆", {"definition": "借入资金放大投资收益和风险的方式"}),
            ],
            "证券市场": [
                ("A股", {"definition": "中国大陆上市的人民币普通股", "currency": "人民币"}),
                ("港股", {"definition": "在香港交易所上市的股票", "currency": "港币"}),
                ("美股", {"definition": "在美国交易所上市的股票", "currency": "美元"}),
                ("B股", {"definition": "中国大陆上市的外币股票", "currency": "外币"}),
            ],
        }

        for category, concepts in concept_categories.items():
            for concept_name, attrs in concepts:
                self.graph.add_node(concept_name, name=concept_name, node_type="concept", **attrs)
                self.graph.add_edge(concept_name, category, relation="IS_A", weight=1.0)


        # === 属性节点 ===
        properties = [
            "高风险", "中风险", "低风险", "极低风险",
            "高流动性", "中流动性", "低流动性",
            "高门槛", "中门槛", "低门槛",
            "资本增值", "利息收入", "分红收益",
            "宽松政策", "紧缩政策",
        ]
        for prop in properties:
            self.graph.add_node(prop, name=prop, node_type="property")

        # === HAS_PROPERTY 关系 ===
        property_mappings = {
            "股票": ["高风险", "高流动性", "低门槛", "资本增值"],
            "债券": ["中风险", "中流动性", "中门槛", "利息收入"],
            "基金": ["中风险", "高流动性", "低门槛"],
            "期货": ["高风险", "高流动性", "高门槛"],
            "期权": ["高风险", "中流动性", "高门槛"],
            "信托": ["中风险", "低流动性", "高门槛"],
            "ETF": ["中风险", "高流动性", "低门槛"],
            "股票基金": ["高风险", "高流动性", "低门槛", "资本增值"],
            "债券基金": ["低风险", "中流动性", "低门槛", "利息收入"],
            "货币基金": ["极低风险", "高流动性", "低门槛", "利息收入"],
            "混合基金": ["中风险", "中流动性", "低门槛"],
            "指数基金": ["中风险", "高流动性", "低门槛"],
            "公募基金": ["中风险", "高流动性", "低门槛"],
            "私募基金": ["高风险", "低流动性", "高门槛", "资本增值"],
            "对冲基金": ["高风险", "低流动性", "高门槛"],
            "主动基金": ["中风险", "中流动性", "低门槛"],
            "被动基金": ["中风险", "高流动性", "低门槛"],
            "活期存款": ["极低风险", "高流动性", "低门槛", "利息收入"],
            "定期存款": ["极低风险", "低流动性", "低门槛", "利息收入"],
            "大额存单": ["极低风险", "低流动性", "中门槛", "利息收入"],
            "融资": ["高风险", "高流动性", "高门槛"],
            "融券": ["高风险", "高流动性", "高门槛"],
            "降准": ["宽松政策"],
            "降息": ["宽松政策"],
            "加息": ["紧缩政策"],
            "量化宽松": ["宽松政策"],
            "缩表": ["紧缩政策"],
        }

        for concept, props in property_mappings.items():
            for prop in props:
                self.graph.add_edge(concept, prop, relation="HAS_PROPERTY", weight=0.8)

        # === RELATED_TO 关系 ===
        related_pairs = [
            ("股票", "证券交易所"),
            ("基金", "基金公司"),
            ("ETF", "指数基金"),
            ("ETF", "股票"),
            ("ETF", "证券交易所"),
            ("期权", "期货"),
            ("融资", "杠杆"),
            ("融券", "做空"),
            ("通货膨胀", "加息"),
            ("通货紧缩", "降息"),
            ("牛市", "做多"),
            ("熊市", "做空"),
            ("公募基金", "基金"),
            ("私募基金", "基金"),
            ("私募基金", "对冲基金"),
            ("主动基金", "基金"),
            ("被动基金", "指数基金"),
            ("股票基金", "股票"),
            ("债券基金", "债券"),
            ("货币基金", "活期存款"),
            ("指数基金", "ETF"),
            ("市盈率", "股票"),
            ("市净率", "股票"),
            ("ROE", "股票"),
            ("大额存单", "定期存款"),
            ("降准", "商业银行"),
            ("降息", "商业银行"),
            ("A股", "证券交易所"),
        ]

        for src, tgt in related_pairs:
            if self.graph.has_node(src) and self.graph.has_node(tgt):
                self.graph.add_edge(src, tgt, relation="RELATED_TO", weight=0.6)
            elif self.graph.has_node(src):
                # 目标节点不存在就创建
                self.graph.add_node(tgt, name=tgt, node_type="concept")
                self.graph.add_edge(src, tgt, relation="RELATED_TO", weight=0.6)

        # === COMPARED_WITH 常见对比对 ===
        compared_pairs = [
            ("股票", "债券"),
            ("股票基金", "债券基金"),
            ("公募基金", "私募基金"),
            ("主动基金", "被动基金"),
            ("期货", "期权"),
            ("活期存款", "定期存款"),
            ("融资", "融券"),
            ("做多", "做空"),
            ("牛市", "熊市"),
            ("通货膨胀", "通货紧缩"),
            ("降准", "降息"),
            ("商业银行", "投资银行"),
            ("市盈率", "市净率"),
            ("ROE", "ROA"),
            ("A股", "港股"),
            ("A股", "美股"),
        ]

        for src, tgt in compared_pairs:
            if self.graph.has_node(src) and self.graph.has_node(tgt):
                self.graph.add_edge(src, tgt, relation="COMPARED_WITH", weight=0.9)
                self.graph.add_edge(tgt, src, relation="COMPARED_WITH", weight=0.9)

        # === 额外的层级关系 ===
        # 基金子类型归属
        fund_subtypes = ["股票基金", "债券基金", "货币基金", "混合基金", "指数基金"]
        for ft in fund_subtypes:
            if self.graph.has_node(ft):
                self.graph.add_edge(ft, "基金类型", relation="IS_A", weight=1.0)
                self.graph.add_edge(ft, "基金", relation="IS_A", weight=0.8)

        # ETF 额外关系
        if self.graph.has_node("ETF"):
            self.graph.add_edge("ETF", "基金类型", relation="IS_A", weight=1.0)

        # 被动基金 = 指数基金
        if self.graph.has_node("被动基金") and self.graph.has_node("指数基金"):
            self.graph.add_edge("被动基金", "指数基金", relation="RELATED_TO", weight=0.9)

        # === 补充更多二级概念节点和关系，让图谱更丰富 ===
        extra_concepts = {
            "证券交易所": {"definition": "提供证券买卖的有组织市场", "node_type": "concept"},
            "基金公司": {"definition": "从事基金管理业务的金融机构", "node_type": "concept"},
            "基金经理": {"definition": "负责基金投资决策的专业人士", "node_type": "concept"},
            "股息": {"definition": "公司分配给股东的利润", "node_type": "concept"},
            "利率": {"definition": "借贷资金的价格", "node_type": "concept"},
            "收益率": {"definition": "投资回报与投入资本的比率", "node_type": "concept"},
            "风险管理": {"definition": "识别和控制投资风险的过程", "node_type": "concept"},
            "分散投资": {"definition": "将资金分散到不同资产以降低风险", "node_type": "concept"},
            "净值": {"definition": "基金每份额的资产净值", "node_type": "concept"},
            "申购赎回": {"definition": "买入和卖出基金份额的操作", "node_type": "concept"},
            "保证金": {"definition": "期货交易中缴纳的履约保证资金", "node_type": "concept"},
            "合约到期": {"definition": "期货合约约定的到期交割日", "node_type": "concept"},
            "行权价": {"definition": "期权合约约定的买卖价格", "node_type": "concept"},
            "看涨期权": {"definition": "赋予买入标的资产权利的期权", "node_type": "concept"},
            "看跌期权": {"definition": "赋予卖出标的资产权利的期权", "node_type": "concept"},
            "股东": {"definition": "持有公司股份的投资者", "node_type": "concept"},
            "债权人": {"definition": "持有债券的投资者，享有固定收益权", "node_type": "concept"},
            "信用评级": {"definition": "对发行主体偿债能力的评估", "node_type": "concept"},
            "到期收益率": {"definition": "持有债券至到期的年化回报率", "node_type": "concept"},
            "沪深300": {"definition": "反映A股市场大中盘股走势的指数", "node_type": "concept"},
            "上证指数": {"definition": "上海证券交易所综合股价指数", "node_type": "concept"},
            "涨停板": {"definition": "股票当日涨幅达到上限不能再涨", "node_type": "concept"},
            "跌停板": {"definition": "股票当日跌幅达到下限不能再跌", "node_type": "concept"},
            "打新": {"definition": "申购新发行的股票或债券", "node_type": "concept"},
            "IPO": {"definition": "首次公开发行股票", "node_type": "concept"},
        }
        for name, attrs in extra_concepts.items():
            if not self.graph.has_node(name):
                self.graph.add_node(name, name=name, **attrs)

        # 补充二级关系
        extra_relations = [
            # 股票相关延伸
            ("股票", "股息", "RELATED_TO"),
            ("股票", "股东", "RELATED_TO"),
            ("股票", "上证指数", "RELATED_TO"),
            ("股票", "涨停板", "RELATED_TO"),
            ("股票", "IPO", "RELATED_TO"),
            ("IPO", "证券交易所", "RELATED_TO"),
            ("涨停板", "跌停板", "COMPARED_WITH"),
            ("看涨期权", "看跌期权", "COMPARED_WITH"),
            # 债券相关延伸
            ("债券", "债权人", "RELATED_TO"),
            ("债券", "信用评级", "RELATED_TO"),
            ("债券", "到期收益率", "RELATED_TO"),
            ("债券", "利率", "RELATED_TO"),
            # 基金相关延伸
            ("基金", "基金经理", "RELATED_TO"),
            ("基金", "净值", "RELATED_TO"),
            ("基金", "申购赎回", "RELATED_TO"),
            ("基金", "分散投资", "RELATED_TO"),
            ("基金", "风险管理", "RELATED_TO"),
            ("主动基金", "基金经理", "RELATED_TO"),
            ("指数基金", "沪深300", "RELATED_TO"),
            ("ETF", "沪深300", "RELATED_TO"),
            # 期货/期权相关延伸
            ("期货", "保证金", "RELATED_TO"),
            ("期货", "合约到期", "RELATED_TO"),
            ("期权", "行权价", "RELATED_TO"),
            ("期权", "看涨期权", "RELATED_TO"),
            ("期权", "看跌期权", "RELATED_TO"),
            ("看涨期权", "期权", "IS_A"),
            ("看跌期权", "期权", "IS_A"),
            # 融资融券延伸
            ("融资", "保证金", "RELATED_TO"),
            ("融资", "利率", "RELATED_TO"),
            ("融券", "保证金", "RELATED_TO"),
            ("融资", "证券交易所", "RELATED_TO"),
            # 利率相关
            ("利率", "降息", "RELATED_TO"),
            ("利率", "加息", "RELATED_TO"),
            ("利率", "收益率", "RELATED_TO"),
            # 打新
            ("打新", "IPO", "RELATED_TO"),
            ("打新", "股票", "RELATED_TO"),
            # 收益率
            ("收益率", "风险管理", "RELATED_TO"),
        ]
        for src, tgt, rel in extra_relations:
            if self.graph.has_node(src) and self.graph.has_node(tgt):
                if not self.graph.has_edge(src, tgt):
                    self.graph.add_edge(src, tgt, relation=rel, weight=0.6)
                    if rel == "COMPARED_WITH":
                        self.graph.add_edge(tgt, src, relation=rel, weight=0.6)

        print(f"[OK] 种子图谱构建完成: {self.graph.number_of_nodes()} 节点, {self.graph.number_of_edges()} 边")


    # ==================== 查询接口 ====================

    def find_concept(self, name: str) -> Optional[Dict[str, Any]]:
        """查找概念节点，支持模糊匹配"""
        # 精确匹配
        if self.graph.has_node(name):
            attrs = dict(self.graph.nodes[name])
            return {"id": name, **attrs}

        # 模糊匹配：包含关系
        for node_id, attrs in self.graph.nodes(data=True):
            if attrs.get("node_type") == "concept":
                if name in node_id or node_id in name:
                    return {"id": node_id, **attrs}
                # 检查别名
                if attrs.get("alias") and name in attrs["alias"]:
                    return {"id": node_id, **attrs}

        return None

    def get_concept_context(self, concept_name: str) -> Dict[str, Any]:
        """获取单个概念的图上下文"""
        node = self.find_concept(concept_name)
        if not node:
            return {"found": False, "concept": concept_name, "context": ""}

        node_id = node["id"]

        # 获取所有出边关系
        out_edges = list(self.graph.out_edges(node_id, data=True))
        # 获取所有入边关系
        in_edges = list(self.graph.in_edges(node_id, data=True))

        # 分类整理关系
        categories = []
        properties = []
        related = []
        compared = []

        for _, target, data in out_edges:
            rel = data.get("relation", "")
            target_attrs = dict(self.graph.nodes[target]) if self.graph.has_node(target) else {}
            if rel == "IS_A":
                categories.append(target)
            elif rel == "HAS_PROPERTY":
                properties.append(target)
            elif rel == "RELATED_TO":
                related.append({"name": target, **target_attrs})
            elif rel == "COMPARED_WITH":
                compared.append({"name": target, **target_attrs})

        for source, _, data in in_edges:
            rel = data.get("relation", "")
            source_attrs = dict(self.graph.nodes[source]) if self.graph.has_node(source) else {}
            if rel == "RELATED_TO":
                related.append({"name": source, **source_attrs})
            elif rel == "COMPARED_WITH":
                if source not in [c["name"] for c in compared]:
                    compared.append({"name": source, **source_attrs})

        # 生成文本上下文
        context_parts = []
        context_parts.append(f"概念：{node_id}")
        if node.get("definition"):
            context_parts.append(f"定义：{node['definition']}")
        if categories:
            context_parts.append(f"所属类别：{', '.join(categories)}")
        if properties:
            context_parts.append(f"特征属性：{', '.join(properties)}")
        if related:
            context_parts.append(f"相关概念：{', '.join([r['name'] for r in related[:5]])}")
        if compared:
            context_parts.append(f"常见对比：{', '.join([c['name'] for c in compared[:5]])}")

        return {
            "found": True,
            "concept": node_id,
            "node": node,
            "categories": categories,
            "properties": properties,
            "related": related,
            "compared": compared,
            "context": "\n".join(context_parts)
        }

    def get_comparison_context(self, concept1: str, concept2: str) -> GraphQueryResult:
        """获取两个概念的对比上下文（核心方法）"""
        ctx1 = self.get_concept_context(concept1)
        ctx2 = self.get_concept_context(concept2)

        node1 = ctx1.get("node", {}).get("id", concept1) if ctx1.get("found") else concept1
        node2 = ctx2.get("node", {}).get("id", concept2) if ctx2.get("found") else concept2

        # 计算可比较性
        comparability_score = self._calculate_comparability(node1, node2, ctx1, ctx2)

        # 寻找共同祖先（共同类别）
        common_ancestors = self._find_common_ancestors(node1, node2)

        # 寻找连接路径
        paths = self._find_paths(node1, node2)

        # 收集子图节点和边
        subgraph_nodes = set()
        subgraph_edges = []

        for concept_id, ctx in [(node1, ctx1), (node2, ctx2)]:
            if ctx.get("found"):
                subgraph_nodes.add(concept_id)
                for cat in ctx.get("categories", []):
                    subgraph_nodes.add(cat)
                for prop in ctx.get("properties", []):
                    subgraph_nodes.add(prop)
                for rel in ctx.get("related", [])[:3]:
                    subgraph_nodes.add(rel["name"])

        for src, tgt, data in self.graph.edges(data=True):
            if src in subgraph_nodes and tgt in subgraph_nodes:
                subgraph_edges.append({"source": src, "target": tgt, **data})

        # 生成对比上下文文本
        context = self._generate_comparison_text(node1, node2, ctx1, ctx2, common_ancestors, paths)

        nodes_data = []
        for n_id in subgraph_nodes:
            if self.graph.has_node(n_id):
                nodes_data.append({"id": n_id, **dict(self.graph.nodes[n_id])})

        return GraphQueryResult(
            nodes=nodes_data,
            edges=subgraph_edges,
            paths=paths,
            context=context,
            comparability_score=comparability_score,
            common_ancestors=common_ancestors
        )

    def _calculate_comparability(self, node1: str, node2: str, ctx1: Dict, ctx2: Dict) -> float:
        """计算两个概念的可比较性评分"""
        score = 0.0

        # 1. 是否有直接 COMPARED_WITH 关系 (+0.4)
        if self.graph.has_node(node1) and self.graph.has_node(node2):
            if self.graph.has_edge(node1, node2):
                edge_data = self.graph.edges[node1, node2]
                if edge_data.get("relation") == "COMPARED_WITH":
                    score += 0.4

        # 2. 是否有共同类别 (+0.3)
        cats1 = set(ctx1.get("categories", []))
        cats2 = set(ctx2.get("categories", []))
        common_cats = cats1 & cats2
        if common_cats:
            score += 0.3

        # 3. 是否有共同属性 (+0.2)
        props1 = set(ctx1.get("properties", []))
        props2 = set(ctx2.get("properties", []))
        if props1 and props2:
            # Jaccard 相似度
            intersection = props1 & props2
            union = props1 | props2
            if union:
                score += 0.2 * (len(intersection) / len(union))

        # 4. 路径可达性 (+0.1)
        if self.graph.has_node(node1) and self.graph.has_node(node2):
            undirected = self.graph.to_undirected()
            try:
                path_length = nx.shortest_path_length(undirected, node1, node2)
                if path_length <= 3:
                    score += 0.1
            except nx.NetworkXNoPath:
                pass

        return min(score, 1.0)

    def _find_common_ancestors(self, node1: str, node2: str) -> List[str]:
        """查找共同祖先（共同的 IS_A 目标）"""
        def get_ancestors(node: str) -> Set[str]:
            ancestors = set()
            if not self.graph.has_node(node):
                return ancestors
            for _, target, data in self.graph.out_edges(node, data=True):
                if data.get("relation") == "IS_A":
                    ancestors.add(target)
                    # 递归向上
                    ancestors.update(get_ancestors(target))
            return ancestors

        ancestors1 = get_ancestors(node1)
        ancestors2 = get_ancestors(node2)
        return list(ancestors1 & ancestors2)

    def _find_paths(self, node1: str, node2: str, max_length: int = 4) -> List[List[str]]:
        """查找两节点之间的路径"""
        paths = []
        if not (self.graph.has_node(node1) and self.graph.has_node(node2)):
            return paths

        undirected = self.graph.to_undirected()
        try:
            for path in nx.all_simple_paths(undirected, node1, node2, cutoff=max_length):
                paths.append(path)
                if len(paths) >= 3:  # 最多3条路径
                    break
        except nx.NetworkXNoPath:
            pass

        return paths

    def _generate_comparison_text(
        self, node1: str, node2: str,
        ctx1: Dict, ctx2: Dict,
        common_ancestors: List[str],
        paths: List[List[str]]
    ) -> str:
        """生成对比上下文的文本描述"""
        parts = []

        parts.append(f"=== 知识图谱上下文：{node1} vs {node2} ===")

        # 概念基本信息
        if ctx1.get("found"):
            node_data = ctx1["node"]
            parts.append(f"\n【{node1}】")
            if node_data.get("definition"):
                parts.append(f"  定义：{node_data['definition']}")
            if ctx1.get("categories"):
                parts.append(f"  类别：{', '.join(ctx1['categories'])}")
            if ctx1.get("properties"):
                parts.append(f"  属性：{', '.join(ctx1['properties'])}")

        if ctx2.get("found"):
            node_data = ctx2["node"]
            parts.append(f"\n【{node2}】")
            if node_data.get("definition"):
                parts.append(f"  定义：{node_data['definition']}")
            if ctx2.get("categories"):
                parts.append(f"  类别：{', '.join(ctx2['categories'])}")
            if ctx2.get("properties"):
                parts.append(f"  属性：{', '.join(ctx2['properties'])}")

        # 关系分析
        if common_ancestors:
            parts.append(f"\n【共同类别】{', '.join(common_ancestors)}")

        if paths:
            parts.append(f"\n【关联路径】")
            for path in paths[:2]:
                parts.append(f"  {' → '.join(path)}")

        # 差异属性
        props1 = set(ctx1.get("properties", []))
        props2 = set(ctx2.get("properties", []))
        only1 = props1 - props2
        only2 = props2 - props1
        if only1:
            parts.append(f"\n【{node1}独有特征】{', '.join(only1)}")
        if only2:
            parts.append(f"\n【{node2}独有特征】{', '.join(only2)}")

        return "\n".join(parts)


    # ==================== 图谱扩展接口 ====================

    def add_concept(self, name: str, node_type: str = "concept", **attrs):
        """添加概念节点"""
        self.graph.add_node(name, name=name, node_type=node_type, **attrs)

    def add_relation(self, source: str, target: str, relation: str, weight: float = 1.0, **attrs):
        """添加关系边"""
        self.graph.add_edge(source, target, relation=relation, weight=weight, **attrs)

    def add_triplets(self, triplets: List[Tuple[str, str, str]]):
        """批量添加三元组 (subject, relation, object)"""
        for subj, rel, obj in triplets:
            if not self.graph.has_node(subj):
                self.graph.add_node(subj, name=subj, node_type="concept")
            if not self.graph.has_node(obj):
                self.graph.add_node(obj, name=obj, node_type="concept")
            self.graph.add_edge(subj, obj, relation=rel, weight=0.7)

    def get_neighbors(self, concept: str, relation: Optional[str] = None, depth: int = 1) -> List[Dict[str, Any]]:
        """获取邻居节点"""
        if not self.graph.has_node(concept):
            return []

        neighbors = []
        visited = set()

        def _traverse(node: str, current_depth: int):
            if current_depth > depth or node in visited:
                return
            visited.add(node)

            for _, target, data in self.graph.out_edges(node, data=True):
                if relation and data.get("relation") != relation:
                    continue
                if target not in visited:
                    neighbors.append({
                        "name": target,
                        "relation": data.get("relation"),
                        "depth": current_depth,
                        **dict(self.graph.nodes.get(target, {}))
                    })
                    if current_depth < depth:
                        _traverse(target, current_depth + 1)

            for source, _, data in self.graph.in_edges(node, data=True):
                if relation and data.get("relation") != relation:
                    continue
                if source not in visited:
                    neighbors.append({
                        "name": source,
                        "relation": f"reverse_{data.get('relation')}",
                        "depth": current_depth,
                        **dict(self.graph.nodes.get(source, {}))
                    })
                    if current_depth < depth:
                        _traverse(source, current_depth + 1)

        _traverse(concept, 1)
        return neighbors

    def get_stats(self) -> Dict[str, Any]:
        """获取图谱统计信息"""
        node_types = {}
        for _, attrs in self.graph.nodes(data=True):
            nt = attrs.get("node_type", "unknown")
            node_types[nt] = node_types.get(nt, 0) + 1

        edge_types = {}
        for _, _, attrs in self.graph.edges(data=True):
            et = attrs.get("relation", "unknown")
            edge_types[et] = edge_types.get(et, 0) + 1

        return {
            "total_nodes": self.graph.number_of_nodes(),
            "total_edges": self.graph.number_of_edges(),
            "node_types": node_types,
            "edge_types": edge_types,
        }


# 全局单例
knowledge_graph_service = KnowledgeGraphService()
