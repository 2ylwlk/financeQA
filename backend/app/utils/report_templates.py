"""
报告模板生成工具
用于生成标准化的可视化和表格分析报告
"""
from typing import Dict, List, Any
from datetime import datetime


def generate_visual_report_html(concept: str, analysis_data: Dict[str, Any]) -> str:
    """
    生成单概念可视化分析报告HTML
    
    Args:
        concept: 概念名称
        analysis_data: AI生成的分析数据，包含：
            - definition: 定义
            - characteristics: 特征列表
            - applications: 应用场景列表
            - risks: 风险列表
            - examples: 案例列表
    """
    current_time = datetime.now().strftime("%Y年%m月%d日 %H:%M")
    
    # 提取数据
    definition = analysis_data.get('definition', '暂无定义')
    characteristics = analysis_data.get('characteristics', [])
    applications = analysis_data.get('applications', [])
    risks = analysis_data.get('risks', [])
    examples = analysis_data.get('examples', [])
    
    # 生成特征HTML
    characteristics_html = ""
    for i, char in enumerate(characteristics, 1):
        characteristics_html += f"""
        <div class="feature-card">
            <div class="feature-number">{i}</div>
            <div class="feature-content">
                <h4>{char.get('title', f'特征{i}')}</h4>
                <p>{char.get('description', '')}</p>
            </div>
        </div>
        """
    
    # 生成应用场景HTML
    applications_html = ""
    for app in applications:
        applications_html += f"""
        <div class="application-item">
            <div class="app-icon">💼</div>
            <div class="app-content">
                <h4>{app.get('scenario', '应用场景')}</h4>
                <p>{app.get('description', '')}</p>
            </div>
        </div>
        """
    
    # 生成风险HTML
    risks_html = ""
    for risk in risks:
        risk_level = risk.get('level', 'medium')
        risk_color = {'high': '#ef4444', 'medium': '#f59e0b', 'low': '#10b981'}.get(risk_level, '#f59e0b')
        risk_level_text = {'high': '高风险', 'medium': '中风险', 'low': '低风险'}.get(risk_level, '中风险')
        risks_html += f"""
        <div class="risk-item" style="border-left-color: {risk_color};">
            <div class="risk-header">
                <span class="risk-title">{risk.get('type', '风险类型')}</span>
                <span class="risk-badge" style="background-color: {risk_color}20; color: {risk_color};">
                    {risk_level_text}
                </span>
            </div>
            <p class="risk-desc">{risk.get('description', '')}</p>
            <p class="risk-mitigation"><strong>应对措施：</strong>{risk.get('mitigation', '暂无')}</p>
        </div>
        """
    
    # 生成案例HTML
    examples_html = ""
    for example in examples:
        examples_html += f"""
        <div class="example-card">
            <h4 class="example-title">{example.get('title', '案例')}</h4>
            <p class="example-desc">{example.get('description', '')}</p>
            <div class="example-insight">
                <strong>💡 启示：</strong>{example.get('insight', '')}
            </div>
        </div>
        """
    
    html_template = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{concept} - 概念可视化分析报告</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 
                         'Microsoft YaHei', sans-serif;
            line-height: 1.6;
            color: #1e293b;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 40px 20px;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 24px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 60px 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 48px;
            font-weight: 800;
            margin-bottom: 16px;
            text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }}
        
        .header .subtitle {{
            font-size: 18px;
            opacity: 0.95;
            font-weight: 500;
        }}
        
        .header .meta {{
            margin-top: 24px;
            font-size: 14px;
            opacity: 0.85;
        }}
        
        .content {{
            padding: 60px 40px;
        }}
        
        .section {{
            margin-bottom: 60px;
        }}
        
        .section-title {{
            font-size: 32px;
            font-weight: 700;
            color: #667eea;
            margin-bottom: 32px;
            padding-bottom: 16px;
            border-bottom: 4px solid #667eea;
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        
        .section-icon {{
            font-size: 36px;
        }}
        
        .definition-box {{
            background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
            padding: 32px;
            border-radius: 16px;
            border-left: 6px solid #667eea;
            font-size: 18px;
            line-height: 1.8;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
        }}
        
        .feature-card {{
            display: flex;
            gap: 24px;
            padding: 28px;
            background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
            border-radius: 16px;
            margin-bottom: 20px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
            transition: all 0.3s ease;
            border: 2px solid transparent;
        }}
        
        .feature-card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 8px 24px rgba(102, 126, 234, 0.15);
            border-color: #667eea;
        }}
        
        .feature-number {{
            flex-shrink: 0;
            width: 56px;
            height: 56px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 24px;
            font-weight: 700;
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        }}
        
        .feature-content h4 {{
            font-size: 20px;
            font-weight: 600;
            color: #1e293b;
            margin-bottom: 8px;
        }}
        
        .feature-content p {{
            color: #64748b;
            font-size: 16px;
            line-height: 1.7;
        }}
        
        .application-item {{
            display: flex;
            gap: 20px;
            padding: 24px;
            background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
            border-radius: 12px;
            margin-bottom: 16px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
        }}
        
        .app-icon {{
            font-size: 32px;
            flex-shrink: 0;
        }}
        
        .app-content h4 {{
            font-size: 18px;
            font-weight: 600;
            color: #92400e;
            margin-bottom: 6px;
        }}
        
        .app-content p {{
            color: #78350f;
            font-size: 15px;
        }}
        
        .risk-item {{
            padding: 24px;
            background: white;
            border-radius: 12px;
            border-left: 4px solid #f59e0b;
            margin-bottom: 16px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
        }}
        
        .risk-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
        }}
        
        .risk-title {{
            font-size: 18px;
            font-weight: 600;
            color: #1e293b;
        }}
        
        .risk-badge {{
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: 600;
        }}
        
        .risk-desc {{
            color: #64748b;
            margin-bottom: 12px;
            font-size: 15px;
        }}
        
        .risk-mitigation {{
            color: #475569;
            font-size: 14px;
            padding: 12px;
            background: #f8fafc;
            border-radius: 8px;
        }}
        
        .example-card {{
            padding: 28px;
            background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
            border-radius: 12px;
            margin-bottom: 20px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        }}
        
        .example-title {{
            font-size: 20px;
            font-weight: 600;
            color: #1e40af;
            margin-bottom: 12px;
        }}
        
        .example-desc {{
            color: #1e3a8a;
            margin-bottom: 16px;
            font-size: 15px;
            line-height: 1.7;
        }}
        
        .example-insight {{
            padding: 16px;
            background: rgba(255, 255, 255, 0.7);
            border-radius: 8px;
            color: #1e40af;
            font-size: 14px;
        }}
        
        .footer {{
            background: #f8fafc;
            padding: 32px 40px;
            text-align: center;
            color: #64748b;
            font-size: 14px;
            border-top: 1px solid #e2e8f0;
        }}
        
        @media print {{
            body {{
                background: white;
                padding: 0;
            }}
            .container {{
                box-shadow: none;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{concept}</h1>
            <div class="subtitle">概念可视化分析报告</div>
            <div class="meta">生成时间：{current_time} | 金融智学平台</div>
        </div>
        
        <div class="content">
            <!-- 定义 -->
            <div class="section">
                <h2 class="section-title">
                    <span class="section-icon">📖</span>
                    概念定义
                </h2>
                <div class="definition-box">
                    {definition}
                </div>
            </div>
            
            <!-- 核心特征 -->
            <div class="section">
                <h2 class="section-title">
                    <span class="section-icon">⭐</span>
                    核心特征
                </h2>
                {characteristics_html if characteristics_html else '<p style="color: #64748b;">暂无特征数据</p>'}
            </div>
            
            <!-- 应用场景 -->
            <div class="section">
                <h2 class="section-title">
                    <span class="section-icon">🎯</span>
                    应用场景
                </h2>
                {applications_html if applications_html else '<p style="color: #64748b;">暂无应用场景数据</p>'}
            </div>
            
            <!-- 风险提示 -->
            <div class="section">
                <h2 class="section-title">
                    <span class="section-icon">⚠️</span>
                    风险提示
                </h2>
                {risks_html if risks_html else '<p style="color: #64748b;">暂无风险数据</p>'}
            </div>
            
            <!-- 实际案例 -->
            <div class="section">
                <h2 class="section-title">
                    <span class="section-icon">📊</span>
                    实际案例
                </h2>
                {examples_html if examples_html else '<p style="color: #64748b;">暂无案例数据</p>'}
            </div>
        </div>
        
        <div class="footer">
            <p>本报告由金融智学平台AI智能生成</p>
            <p style="margin-top: 8px;">报告内容仅供学习参考，不构成投资建议</p>
        </div>
    </div>
</body>
</html>
    """
    
    return html_template


def generate_comparison_table_html(concept1: str, concept2: str, comparison_data: Dict[str, Any]) -> str:
    """
    生成多概念对比表格报告HTML
    
    Args:
        concept1: 第一个概念
        concept2: 第二个概念
        comparison_data: 对比数据，包含：
            - dimensions: 对比维度列表，每个维度包含 name, concept1_value, concept2_value
            - summary: 总结
            - recommendations: 建议列表
    """
    current_time = datetime.now().strftime("%Y年%m月%d日 %H:%M")
    
    dimensions = comparison_data.get('dimensions', [])
    summary = comparison_data.get('summary', '暂无总结')
    recommendations = comparison_data.get('recommendations', [])
    
    # 生成表格行
    table_rows = ""
    for dim in dimensions:
        table_rows += f"""
        <tr>
            <td class="dimension-cell">{dim.get('name', '维度')}</td>
            <td class="value-cell">{dim.get('concept1_value', '-')}</td>
            <td class="value-cell">{dim.get('concept2_value', '-')}</td>
        </tr>
        """
    
    # 生成建议HTML
    recommendations_html = ""
    for i, rec in enumerate(recommendations, 1):
        recommendations_html += f"""
        <div class="recommendation-item">
            <div class="rec-number">{i}</div>
            <div class="rec-content">
                <h4>{rec.get('title', f'建议{i}')}</h4>
                <p>{rec.get('description', '')}</p>
            </div>
        </div>
        """
    
    html_template = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{concept1} vs {concept2} - 对比分析报告</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 
                         'Microsoft YaHei', sans-serif;
            line-height: 1.6;
            color: #1e293b;
            background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
            padding: 40px 20px;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 24px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
            color: white;
            padding: 60px 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 48px;
            font-weight: 800;
            margin-bottom: 16px;
            text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }}
        
        .vs-badge {{
            display: inline-block;
            background: rgba(255, 255, 255, 0.2);
            padding: 8px 24px;
            border-radius: 24px;
            font-size: 24px;
            font-weight: 700;
            margin: 0 16px;
        }}
        
        .header .subtitle {{
            font-size: 18px;
            opacity: 0.95;
            font-weight: 500;
            margin-top: 16px;
        }}
        
        .header .meta {{
            margin-top: 24px;
            font-size: 14px;
            opacity: 0.85;
        }}
        
        .content {{
            padding: 60px 40px;
        }}
        
        .section {{
            margin-bottom: 60px;
        }}
        
        .section-title {{
            font-size: 32px;
            font-weight: 700;
            color: #06b6d4;
            margin-bottom: 32px;
            padding-bottom: 16px;
            border-bottom: 4px solid #06b6d4;
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        
        .comparison-table {{
            width: 100%;
            border-collapse: separate;
            border-spacing: 0;
            background: white;
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        }}
        
        .comparison-table thead {{
            background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
            color: white;
        }}
        
        .comparison-table th {{
            padding: 24px 20px;
            text-align: left;
            font-size: 18px;
            font-weight: 600;
        }}
        
        .comparison-table th:first-child {{
            width: 25%;
        }}
        
        .comparison-table tbody tr {{
            transition: all 0.2s ease;
        }}
        
        .comparison-table tbody tr:hover {{
            background: #f8fafc;
        }}
        
        .comparison-table tbody tr:nth-child(even) {{
            background: #fafafa;
        }}
        
        .comparison-table tbody tr:nth-child(even):hover {{
            background: #f1f5f9;
        }}
        
        .dimension-cell {{
            padding: 20px;
            font-weight: 600;
            color: #1e293b;
            background: linear-gradient(90deg, #f8fafc 0%, #ffffff 100%);
            border-right: 3px solid #e2e8f0;
        }}
        
        .value-cell {{
            padding: 20px;
            color: #475569;
            font-size: 15px;
            line-height: 1.7;
        }}
        
        .summary-box {{
            background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
            padding: 32px;
            border-radius: 16px;
            border-left: 6px solid #f59e0b;
            font-size: 16px;
            line-height: 1.8;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
            color: #78350f;
        }}
        
        .recommendation-item {{
            display: flex;
            gap: 20px;
            padding: 24px;
            background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
            border-radius: 12px;
            margin-bottom: 16px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
        }}
        
        .rec-number {{
            flex-shrink: 0;
            width: 48px;
            height: 48px;
            background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
            color: white;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;
            font-weight: 700;
            box-shadow: 0 4px 12px rgba(6, 182, 212, 0.3);
        }}
        
        .rec-content h4 {{
            font-size: 18px;
            font-weight: 600;
            color: #1e40af;
            margin-bottom: 8px;
        }}
        
        .rec-content p {{
            color: #1e3a8a;
            font-size: 15px;
        }}
        
        .footer {{
            background: #f8fafc;
            padding: 32px 40px;
            text-align: center;
            color: #64748b;
            font-size: 14px;
            border-top: 1px solid #e2e8f0;
        }}
        
        @media print {{
            body {{
                background: white;
                padding: 0;
            }}
            .container {{
                box-shadow: none;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>
                {concept1}
                <span class="vs-badge">VS</span>
                {concept2}
            </h1>
            <div class="subtitle">概念对比分析报告</div>
            <div class="meta">生成时间：{current_time} | 金融智学平台</div>
        </div>
        
        <div class="content">
            <!-- 对比表格 -->
            <div class="section">
                <h2 class="section-title">📊 详细对比</h2>
                <table class="comparison-table">
                    <thead>
                        <tr>
                            <th>对比维度</th>
                            <th>{concept1}</th>
                            <th>{concept2}</th>
                        </tr>
                    </thead>
                    <tbody>
                        {table_rows if table_rows else '<tr><td colspan="3" style="text-align: center; padding: 40px; color: #64748b;">暂无对比数据</td></tr>'}
                    </tbody>
                </table>
            </div>
            
            <!-- 总结 -->
            <div class="section">
                <h2 class="section-title">💡 分析总结</h2>
                <div class="summary-box">
                    {summary}
                </div>
            </div>
            
            <!-- 建议 -->
            {f'''
            <div class="section">
                <h2 class="section-title">🎯 选择建议</h2>
                {recommendations_html}
            </div>
            ''' if recommendations_html else ''}
        </div>
        
        <div class="footer">
            <p>本报告由金融智学平台AI智能生成</p>
            <p style="margin-top: 8px;">报告内容仅供学习参考，不构成投资建议</p>
        </div>
    </div>
</body>
</html>
    """
    
    return html_template
