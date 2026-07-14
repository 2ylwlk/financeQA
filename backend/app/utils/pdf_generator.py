"""
PDF报告生成器
用于生成新闻分析报告
"""
from datetime import datetime
from typing import Dict, Any, List
import os
import logging

logger = logging.getLogger(__name__)


class PDFGenerator:
    """PDF生成器类"""
    
    def __init__(self):
        self.reportlab_available = False
        
        # 尝试导入 reportlab
        try:
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            
            self.reportlab_available = True
            logger.info("ReportLab 初始化成功")
        except ImportError:
            logger.warning("ReportLab 未安装，PDF生成功能不可用")

    async def generate_news_analysis_report(self, title: str, content: str, source: str, analysis_data: Dict[str, Any], user_name: str) -> str:
        """生成新闻分析PDF报告（异步版本）"""
        
        # 确保导出目录存在
        export_dir = "./exports"
        os.makedirs(export_dir, exist_ok=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_title = "".join(c for c in title[:20] if c.isalnum() or c in (' ', '-', '_')).rstrip()
        filename = f"{safe_title}_{timestamp}.pdf"
        output_path = os.path.join(export_dir, filename)
        
        # 准备新闻数据
        news_data = {
            "title": title,
            "source": source or "未知来源",
            "published_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "category": "财经新闻",
            "summary": content[:300] + "..." if len(content) > 300 else content,
            "content": content
        }
        
        return self._generate_pdf_report(news_data, analysis_data, output_path)

    def _generate_pdf_report(self, news_data: Dict[str, Any], analysis_data: Dict[str, Any], output_path: str) -> str:
        """生成新闻分析PDF报告"""
        
        if not self.reportlab_available:
            raise Exception("ReportLab 未安装，无法生成PDF报告")
        
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            
            # 注册中文字体
            try:
                # Windows系统字体路径
                font_path = "C:/Windows/Fonts/msyh.ttc"  # 微软雅黑
                pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
                chinese_font = 'ChineseFont'
            except:
                try:
                    # 备选字体
                    font_path = "C:/Windows/Fonts/simsun.ttc"  # 宋体
                    pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
                    chinese_font = 'ChineseFont'
                except:
                    logger.warning("无法加载中文字体，使用默认字体")
                    chinese_font = 'Helvetica'
            
            # 创建PDF文档
            doc = SimpleDocTemplate(output_path, pagesize=A4)
            story = []
            
            # 获取样式
            styles = getSampleStyleSheet()
            
            # 自定义样式 - 使用中文字体
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontName=chinese_font,
                fontSize=18,
                spaceAfter=30,
                alignment=1  # 居中
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontName=chinese_font,
                fontSize=14,
                spaceAfter=12,
                textColor=colors.darkblue
            )
            
            normal_style = ParagraphStyle(
                'CustomNormal',
                parent=styles['Normal'],
                fontName=chinese_font,
                fontSize=10,
                spaceAfter=6
            )
            
            # 标题
            story.append(Paragraph("新闻知识链解读报告", title_style))
            story.append(Spacer(1, 20))
            
            # 新闻基本信息
            story.append(Paragraph("新闻信息", heading_style))
            
            # 使用Paragraph包装以支持长文本换行
            news_info = [
                [Paragraph("标题", normal_style), Paragraph(news_data.get("title", ""), normal_style)],
                [Paragraph("来源", normal_style), Paragraph(news_data.get("source", ""), normal_style)],
                [Paragraph("发布时间", normal_style), Paragraph(str(news_data.get("published_at", "")), normal_style)],
                [Paragraph("分类", normal_style), Paragraph(news_data.get("category", ""), normal_style)]
            ]
            
            news_table = Table(news_info, colWidths=[1.2*inch, 4.3*inch])
            news_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), chinese_font),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'TOP')
            ]))
            
            story.append(news_table)
            story.append(Spacer(1, 20))
            
            # 新闻摘要
            story.append(Paragraph("新闻摘要", heading_style))
            summary_text = news_data.get("summary", news_data.get("content", ""))
            if len(summary_text) > 500:
                summary_text = summary_text[:500] + "..."
            story.append(Paragraph(summary_text, normal_style))
            story.append(Spacer(1, 20))
            
            # AI分析结果
            story.append(Paragraph("AI分析结果", heading_style))
            
            # 分析摘要
            if analysis_data.get("summary"):
                sub_heading_style = ParagraphStyle('SubHeading', parent=styles['Heading3'], fontName=chinese_font, fontSize=12, spaceAfter=6)
                story.append(Paragraph("分析摘要", sub_heading_style))
                story.append(Paragraph(analysis_data["summary"], normal_style))
                story.append(Spacer(1, 12))
            
            # 相关概念
            if analysis_data.get("concepts"):
                sub_heading_style = ParagraphStyle('SubHeading', parent=styles['Heading3'], fontName=chinese_font, fontSize=12)
                story.append(Paragraph("关键知识点", sub_heading_style))
                concepts_text = "、".join(analysis_data["concepts"]) if isinstance(analysis_data["concepts"], list) else str(analysis_data["concepts"])
                story.append(Paragraph(concepts_text, normal_style))
                story.append(Spacer(1, 12))
            
            # 知识链详解
            knowledge_chain = analysis_data.get("knowledge_chain")
            if knowledge_chain and knowledge_chain.get("chains"):
                sub_heading_style = ParagraphStyle('SubHeading', parent=styles['Heading3'], fontName=chinese_font, fontSize=12, spaceAfter=8)
                story.append(Paragraph("知识链详解", sub_heading_style))
                
                for i, chain in enumerate(knowledge_chain["chains"], 1):
                    # 知识点标题
                    chain_title_style = ParagraphStyle('ChainTitle', parent=normal_style, fontName=chinese_font, fontSize=11, spaceAfter=4, textColor=colors.darkblue)
                    story.append(Paragraph(f"{i}. {chain.get('keyword', '')}", chain_title_style))
                    
                    # 定义
                    if chain.get("definition"):
                        story.append(Paragraph(f"  定义：{chain['definition']}", normal_style))
                    
                    # 在本文中的角色
                    if chain.get("context"):
                        story.append(Paragraph(f"  本文关联：{chain['context']}", normal_style))
                    
                    # 延伸知识
                    extensions = chain.get("extensions", [])
                    if extensions:
                        for ext in extensions:
                            ext_title = ext.get("title", "")
                            ext_content = ext.get("content", "")
                            if ext_title and ext_content:
                                story.append(Paragraph(f"  · {ext_title}：{ext_content}", normal_style))
                    
                    # 关联概念
                    related = chain.get("related", [])
                    if related:
                        story.append(Paragraph(f"  关联概念：{'、'.join(related)}", normal_style))
                    
                    story.append(Spacer(1, 8))
                
                story.append(Spacer(1, 12))
            
            # 详细分析表格 - 使用Paragraph包装文本以支持自动换行
            story.append(Paragraph("要点总结", ParagraphStyle('SubHeading2', parent=styles['Heading3'], fontName=chinese_font, fontSize=12, spaceAfter=8)))
            
            analysis_info = [
                [Paragraph("维度", ParagraphStyle('TableHeader', parent=normal_style, fontName=chinese_font, fontSize=10, textColor=colors.whitesmoke, alignment=1)), 
                 Paragraph("分析内容", ParagraphStyle('TableHeader', parent=normal_style, fontName=chinese_font, fontSize=10, textColor=colors.whitesmoke, alignment=1))],
                [Paragraph("核心要义", normal_style), Paragraph(analysis_data.get("policy_goal", ""), normal_style)],
                [Paragraph("市场影响", normal_style), Paragraph(analysis_data.get("market_impact", ""), normal_style)],
                [Paragraph("与你相关", normal_style), Paragraph(analysis_data.get("personal_impact", ""), normal_style)],
                [Paragraph("注意事项", normal_style), Paragraph(analysis_data.get("risk_warning", ""), normal_style)],
                [Paragraph("建议", normal_style), Paragraph(analysis_data.get("investment_advice", ""), normal_style)]
            ]
            
            analysis_table = Table(analysis_info, colWidths=[1.2*inch, 4.3*inch])
            analysis_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
                ('BACKGROUND', (0, 1), (0, -1), colors.lightgrey),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), chinese_font),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'TOP')
            ]))
            
            story.append(analysis_table)
            story.append(Spacer(1, 20))
            
            # 报告生成信息
            story.append(Paragraph("报告信息", heading_style))
            report_info = [
                [Paragraph("生成时间", normal_style), Paragraph(datetime.now().strftime("%Y-%m-%d %H:%M:%S"), normal_style)],
                [Paragraph("生成系统", normal_style), Paragraph("金融智学平台 · AI知识链分析", normal_style)],
                [Paragraph("免责声明", normal_style), Paragraph("本报告由AI生成，仅供学习参考，不构成投资建议", normal_style)]
            ]
            
            report_table = Table(report_info, colWidths=[1.2*inch, 4.3*inch])
            report_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), chinese_font),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'TOP')
            ]))
            
            story.append(report_table)
            
            # 生成PDF
            doc.build(story)
            
            logger.info(f"PDF报告生成成功: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"PDF生成失败: {e}")
            raise Exception(f"PDF生成失败: {str(e)}")


# 全局PDF生成器实例
pdf_generator = PDFGenerator()


def generate_news_analysis_pdf(analysis, user):
    """
    生成新闻分析PDF报告
    
    Args:
        analysis: NewsAnalysis对象
        user: User对象
        
    Returns:
        PDF文件路径
    """
    try:
        # 确保导出目录存在
        export_dir = "./exports"
        os.makedirs(export_dir, exist_ok=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"新闻分析报告_{timestamp}.pdf"
        output_path = os.path.join(export_dir, filename)
        
        # 准备新闻数据
        news_data = {
            "title": "财经新闻分析",
            "source": "聚合数据财经新闻",
            "published_at": analysis.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "category": "财经分析",
            "summary": analysis.summary or "暂无摘要"
        }
        
        # 准备分析数据
        analysis_data = {
            "summary": analysis.summary or "",
            "concepts": analysis.concepts or "[]",
            "policy_goal": analysis.policy_goal or "",
            "market_impact": analysis.market_impact or "",
            "personal_impact": analysis.personal_impact or "",
            "risk_warning": analysis.risk_warning or "",
            "investment_advice": analysis.investment_advice or "",
            "sentiment_score": analysis.sentiment_score or "neutral",
            "importance_level": analysis.importance_level or "medium",
            "time_sensitivity": analysis.time_sensitivity or "normal"
        }
        
        # 生成PDF
        return pdf_generator.generate_news_analysis_report(news_data, analysis_data, output_path)
        
    except Exception as e:
        logger.error(f"生成新闻分析PDF失败: {str(e)}")
        raise Exception(f"生成PDF失败: {str(e)}")