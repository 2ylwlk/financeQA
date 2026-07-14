"""
导出工具：支持导出Excel和HTML报告
"""
from typing import Dict, Any, List
from datetime import datetime
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side


def export_to_excel(data: Any, filepath: str, concepts: List[str] = None):
    """导出数据到Excel"""
    wb = Workbook()
    ws = wb.active
    ws.title = "数据导出"
    
    # 设置样式
    header_font = Font(name='微软雅黑', size=12, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
    normal_font = Font(name='微软雅黑', size=11)
    center_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    left_alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    
    if isinstance(data, list) and concepts:
        # 概念对比表格
        ws['A1'] = '对比维度'
        ws['A1'].font = header_font
        ws['A1'].fill = header_fill
        ws['A1'].alignment = center_alignment
        
        for i, concept in enumerate(concepts):
            cell = ws.cell(row=1, column=i+2)
            cell.value = concept
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center_alignment
        
        for row_idx, item in enumerate(data, start=2):
            ws.cell(row=row_idx, column=1).value = item.get('dimension', '')
            ws.cell(row=row_idx, column=1).font = Font(name='微软雅黑', size=11, bold=True)
            ws.cell(row=row_idx, column=1).alignment = center_alignment
            
            values = item.get('values', [])
            for col_idx, value in enumerate(values, start=2):
                cell = ws.cell(row=row_idx, column=col_idx)
                cell.value = value
                cell.font = normal_font
                cell.alignment = left_alignment
        
        ws.column_dimensions['A'].width = 20
        for i in range(len(concepts)):
            ws.column_dimensions[chr(66 + i)].width = 40
    else:
        # 通用导出
        ws['A1'] = '导出数据'
        ws['A1'].font = header_font
        ws['A1'].fill = header_fill
        
        ws['A2'] = str(data)
        ws['A2'].font = normal_font
        ws['A2'].alignment = left_alignment
    
    wb.save(filepath)
    return filepath


class ExportUtils:
    """导出工具类"""

    @staticmethod
    def _get_export_dir() -> str:
        """获取导出目录，使用绝对路径"""
        # 基础目录设置为 backend 目录
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        export_dir = os.path.join(base_dir, "exports")
        os.makedirs(export_dir, exist_ok=True)
        return export_dir

    @staticmethod
    def export_table_to_excel(data: Dict[str, Any], filename: str = None) -> str:
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"concept_comparison_{timestamp}.xlsx"

        export_dir = ExportUtils._get_export_dir()
        filepath = os.path.join(export_dir, filename)
        
        ExportUtils._generate_comparison_excel(data, filepath)
        
        return filepath
    
    @staticmethod
    def export_visual_to_html(data: Dict[str, Any], filename: str = None) -> str:
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"concept_analysis_{timestamp}.html"

        export_dir = ExportUtils._get_export_dir()
        filepath = os.path.join(export_dir, filename)
        
        html_content = ExportUtils._generate_single_concept_html(data)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return filepath
    
    @staticmethod
    def _generate_comparison_excel(data: Dict[str, Any], filepath: str) -> str:
        """生成对比分析Excel文件"""
        try:
            wb = Workbook()
            wb.remove(wb.active)
            
            concepts = data.get("concepts", [])
            comparison = data.get("comparison", [])
            summary = data.get("summary", "")
            recommendations = data.get("recommendations", [])  # 默认为列表
            
            print(f"[DEBUG] Excel生成 - concepts: {concepts}")
            print(f"[DEBUG] Excel生成 - comparison数量: {len(comparison)}")
            print(f"[DEBUG] Excel生成 - recommendations类型: {type(recommendations)}, 内容: {recommendations}")
            
            header_font = Font(name='微软雅黑', size=12, bold=True, color='FFFFFF')
            header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
            title_font = Font(name='微软雅黑', size=14, bold=True)
            normal_font = Font(name='微软雅黑', size=11)
            center_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            left_alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            
            ws1 = wb.create_sheet("概念对比", 0)
            
            ws1['A1'] = f"概念对比分析：{' vs '.join(concepts)}"
            ws1['A1'].font = title_font
            ws1.merge_cells('A1:' + chr(65 + len(concepts)) + '1')
            ws1['A1'].alignment = center_alignment
            ws1.row_dimensions[1].height = 30
            
            ws1['A2'] = '对比维度'
            ws1['A2'].font = header_font
            ws1['A2'].fill = header_fill
            ws1['A2'].alignment = center_alignment
            ws1['A2'].border = thin_border
            
            for i, concept in enumerate(concepts):
                cell = ws1.cell(row=2, column=i+2)
                cell.value = concept
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = center_alignment
                cell.border = thin_border
            
            for row_idx, item in enumerate(comparison, start=3):
                cell = ws1.cell(row=row_idx, column=1)
                cell.value = item.get('dimension', '')
                cell.font = Font(name='微软雅黑', size=11, bold=True)
                cell.fill = PatternFill(start_color='E7E6E6', end_color='E7E6E6', fill_type='solid')
                cell.alignment = center_alignment
                cell.border = thin_border
                
                values = item.get('values', [])
                for col_idx, value in enumerate(values, start=2):
                    cell = ws1.cell(row=row_idx, column=col_idx)
                    cell.value = value
                    cell.font = normal_font
                    cell.alignment = left_alignment
                    cell.border = thin_border
            
            ws1.column_dimensions['A'].width = 20
            for i in range(len(concepts)):
                ws1.column_dimensions[chr(66 + i)].width = 40
            
            ws2 = wb.create_sheet("总结与建议", 1)
            
            ws2['A1'] = '分析总结'
            ws2['A1'].font = title_font
            ws2.merge_cells('A1:B1')
            ws2.row_dimensions[1].height = 30
            
            ws2['A3'] = '总结'
            ws2['A3'].font = Font(name='微软雅黑', size=11, bold=True)
            ws2['A3'].fill = PatternFill(start_color='E7E6E6', end_color='E7E6E6', fill_type='solid')
            ws2['A3'].alignment = center_alignment
            
            ws2['B3'] = summary
            ws2['B3'].font = normal_font
            ws2['B3'].alignment = left_alignment
            ws2.row_dimensions[3].height = 60
            
            ws2['A5'] = '投资建议'
            ws2['A5'].font = title_font
            ws2.merge_cells('A5:B5')
            ws2.row_dimensions[5].height = 25
            
            # 处理recommendations - 可能是列表或字典
            row = 7
            if isinstance(recommendations, list):
                # 如果是列表，直接遍历
                for rec in recommendations:
                    if isinstance(rec, dict):
                        ws2.cell(row=row, column=1).value = rec.get('title', '建议')
                        ws2.cell(row=row, column=1).font = Font(name='微软雅黑', size=11, bold=True)
                        ws2.cell(row=row, column=1).fill = PatternFill(start_color='E7E6E6', end_color='E7E6E6', fill_type='solid')
                        ws2.cell(row=row, column=1).alignment = center_alignment
                        
                        ws2.cell(row=row, column=2).value = rec.get('description', '')
                        ws2.cell(row=row, column=2).font = normal_font
                        ws2.cell(row=row, column=2).alignment = left_alignment
                        ws2.row_dimensions[row].height = 40
                        row += 1
            elif isinstance(recommendations, dict):
                # 如果是字典，按投资者类型处理
                investor_types = {
                    'conservative': '保守型投资者',
                    'moderate': '稳健型投资者',
                    'aggressive': '激进型投资者'
                }
                
                for key, label in investor_types.items():
                    ws2.cell(row=row, column=1).value = label
                    ws2.cell(row=row, column=1).font = Font(name='微软雅黑', size=11, bold=True)
                    ws2.cell(row=row, column=1).fill = PatternFill(start_color='E7E6E6', end_color='E7E6E6', fill_type='solid')
                    ws2.cell(row=row, column=1).alignment = center_alignment
                    
                    ws2.cell(row=row, column=2).value = recommendations.get(key, '')
                    ws2.cell(row=row, column=2).font = normal_font
                    ws2.cell(row=row, column=2).alignment = left_alignment
                    ws2.row_dimensions[row].height = 40
                    row += 1
            else:
                # 如果都不是，添加默认建议
                ws2.cell(row=row, column=1).value = '投资建议'
                ws2.cell(row=row, column=1).font = Font(name='微软雅黑', size=11, bold=True)
                ws2.cell(row=row, column=1).fill = PatternFill(start_color='E7E6E6', end_color='E7E6E6', fill_type='solid')
                ws2.cell(row=row, column=1).alignment = center_alignment
                
                ws2.cell(row=row, column=2).value = '请根据自身风险承受能力选择合适的投资产品'
                ws2.cell(row=row, column=2).font = normal_font
                ws2.cell(row=row, column=2).alignment = left_alignment
                ws2.row_dimensions[row].height = 40
            
            ws2.column_dimensions['A'].width = 20
            ws2.column_dimensions['B'].width = 80
            
            ws3 = wb.create_sheet("报告信息", 2)
            
            ws3['A1'] = '报告信息'
            ws3['A1'].font = title_font
            ws3.merge_cells('A1:B1')
            
            info_data = [
                ['报告类型', '金融概念对比分析'],
                ['对比概念', ', '.join(concepts)],
                ['生成时间', datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")],
                ['系统版本', 'v1.0.0']
            ]
            
            for row_idx, (label, value) in enumerate(info_data, start=3):
                ws3.cell(row=row_idx, column=1).value = label
                ws3.cell(row=row_idx, column=1).font = Font(name='微软雅黑', size=11, bold=True)
                ws3.cell(row=row_idx, column=1).fill = PatternFill(start_color='E7E6E6', end_color='E7E6E6', fill_type='solid')
                
                ws3.cell(row=row_idx, column=2).value = value
                ws3.cell(row=row_idx, column=2).font = normal_font
            
            ws3.column_dimensions['A'].width = 15
            ws3.column_dimensions['B'].width = 60
            
            print(f"[DEBUG] 保存Excel文件: {filepath}")
            wb.save(filepath)
            print(f"[DEBUG] Excel文件保存成功")
            return filepath
            
        except Exception as e:
            print(f"[ERROR] Excel生成失败: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    @staticmethod
    def _generate_single_concept_html(data: Dict[str, Any]) -> str:
        concept_name = data.get("conceptName", "金融概念")
        category = data.get("category", "")
        definition = data.get("definition", "")
        core_features = data.get("coreFeatures", [])
        characteristics = data.get("characteristics", [])
        scenarios = data.get("scenarios", [])
        pros_and_cons = data.get("prosAndCons", {})
        cases = data.get("cases", [])
        tips = data.get("tips", [])
        related_concepts = data.get("relatedConcepts", [])
        
        radar_dimensions = []
        radar_values = []
        for char in characteristics:
            radar_dimensions.append(char.get("dimension", ""))
            radar_values.append(char.get("score", 0))
        
        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{concept_name} - 概念分析报告</title>
    <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Microsoft YaHei', Arial, sans-serif; line-height: 1.8; color: #333; background: #f5f7fa; }}
        .container {{ max-width: 1200px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px; border-radius: 12px; margin-bottom: 30px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
        .header h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
        .header .category {{ font-size: 1.2em; opacity: 0.9; margin-bottom: 20px; }}
        .header .definition {{ font-size: 1.1em; background: rgba(255,255,255,0.1); padding: 15px; border-radius: 8px; }}
        .section {{ background: white; border-radius: 12px; padding: 30px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
        .section h2 {{ color: #667eea; font-size: 1.8em; margin-bottom: 20px; padding-bottom: 10px; border-bottom: 3px solid #667eea; }}
        .features-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-top: 20px; }}
        .feature-card {{ background: #f7fafc; padding: 20px; border-radius: 8px; border-left: 4px solid #667eea; }}
        .feature-card h3 {{ color: #667eea; margin-bottom: 10px; font-size: 1.2em; }}
        #radarChart {{ width: 100%; height: 500px; margin: 20px 0; }}
        .char-detail {{ margin: 15px 0; padding: 15px; background: #f7fafc; border-radius: 8px; }}
        .char-detail strong {{ color: #667eea; }}
        .scenarios-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin-top: 20px; }}
        .scenario-card {{ background: #f7fafc; padding: 20px; border-radius: 8px; }}
        .scenario-card.high {{ border-left: 4px solid #48bb78; }}
        .scenario-card.medium {{ border-left: 4px solid #ed8936; }}
        .scenario-card.low {{ border-left: 4px solid #f56565; }}
        .scenario-card h3 {{ margin-bottom: 10px; color: #2d3748; }}
        .pros-cons {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px; }}
        .pros, .cons {{ background: #f7fafc; padding: 20px; border-radius: 8px; }}
        .pros {{ border-left: 4px solid #48bb78; }}
        .cons {{ border-left: 4px solid #f56565; }}
        .pros h3, .cons h3 {{ margin-bottom: 15px; }}
        .pros ul, .cons ul {{ list-style: none; padding-left: 0; }}
        .pros li, .cons li {{ padding: 8px 0; padding-left: 25px; position: relative; }}
        .pros li:before {{ content: "✓"; position: absolute; left: 0; color: #48bb78; font-weight: bold; }}
        .cons li:before {{ content: "✗"; position: absolute; left: 0; color: #f56565; font-weight: bold; }}
        .case-card {{ background: #f7fafc; padding: 20px; border-radius: 8px; margin-bottom: 15px; border-left: 4px solid #4299e1; }}
        .case-card h3 {{ color: #4299e1; margin-bottom: 10px; }}
        .case-card .outcome {{ background: white; padding: 15px; border-radius: 6px; margin-top: 10px; font-style: italic; }}
        .tips-grid {{ display: grid; gap: 15px; margin-top: 20px; }}
        .tip-card {{ padding: 15px; border-radius: 8px; display: flex; align-items: start; }}
        .tip-card.risk {{ background: #fff5f5; border-left: 4px solid #f56565; }}
        .tip-card.suggestion {{ background: #f0fff4; border-left: 4px solid #48bb78; }}
        .tip-card.best_practice {{ background: #ebf8ff; border-left: 4px solid #4299e1; }}
        .tip-icon {{ font-size: 1.5em; margin-right: 15px; }}
        .related-concepts {{ display: flex; flex-wrap: wrap; gap: 15px; margin-top: 20px; }}
        .related-concept {{ background: #f7fafc; padding: 15px 20px; border-radius: 8px; border: 2px solid #e2e8f0; }}
        .related-concept strong {{ color: #667eea; }}
        .footer {{ text-align: center; padding: 20px; color: #718096; margin-top: 40px; }}
        @media print {{ body {{ background: white; }} .section {{ box-shadow: none; page-break-inside: avoid; }} }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{concept_name}</h1>
            <div class="category">📊 {category}</div>
            <div class="definition">{definition}</div>
        </div>
"""
        
        if core_features:
            html += """
        <div class="section">
            <h2>核心特征</h2>
            <div class="features-grid">
"""
            for feature in core_features:
                html += f"""
                <div class="feature-card">
                    <h3>{feature.get('title', '')}</h3>
                    <p>{feature.get('description', '')}</p>
                </div>
"""
            html += """
            </div>
        </div>
"""
        
        if characteristics:
            html += """
        <div class="section">
            <h2>特性分析</h2>
            <div id="radarChart"></div>
            <div class="char-details">
"""
            for char in characteristics:
                html += f"""
                <div class="char-detail">
                    <strong>{char.get('dimension', '')}：</strong>{char.get('score', 0)}/10 - {char.get('explanation', '')}
                </div>
"""
            html += """
            </div>
        </div>
"""
        
        if scenarios:
            html += """
        <div class="section">
            <h2>适用场景</h2>
            <div class="scenarios-grid">
"""
            for scenario in scenarios:
                suitability = scenario.get('suitability', 'medium')
                html += f"""
                <div class="scenario-card {suitability}">
                    <h3>{scenario.get('title', '')}</h3>
                    <p>{scenario.get('description', '')}</p>
                </div>
"""
            html += """
            </div>
        </div>
"""
        
        if pros_and_cons:
            html += """
        <div class="section">
            <h2>优势与局限</h2>
            <div class="pros-cons">
                <div class="pros">
                    <h3>✓ 优势</h3>
                    <ul>
"""
            for advantage in pros_and_cons.get('advantages', []):
                html += f"                        <li>{advantage}</li>\n"
            html += """
                    </ul>
                </div>
                <div class="cons">
                    <h3>✗ 局限性</h3>
                    <ul>
"""
            for disadvantage in pros_and_cons.get('disadvantages', []):
                html += f"                        <li>{disadvantage}</li>\n"
            html += """
                    </ul>
                </div>
            </div>
        </div>
"""
        
        if cases:
            html += """
        <div class="section">
            <h2>实际案例</h2>
"""
            for case in cases:
                html += f"""
            <div class="case-card">
                <h3>{case.get('title', '')}</h3>
                <p>{case.get('description', '')}</p>
                <div class="outcome">
                    <strong>结果与启示：</strong> {case.get('outcome', '')}
                </div>
            </div>
"""
            html += """
        </div>
"""
        
        if tips:
            html += """
        <div class="section">
            <h2>注意事项</h2>
            <div class="tips-grid">
"""
            tip_icons = {'risk': '⚠️', 'suggestion': '💡', 'best_practice': '⭐'}
            for tip in tips:
                tip_type = tip.get('type', 'suggestion')
                icon = tip_icons.get(tip_type, '💡')
                html += f"""
                <div class="tip-card {tip_type}">
                    <div class="tip-icon">{icon}</div>
                    <div>{tip.get('content', '')}</div>
                </div>
"""
            html += """
            </div>
        </div>
"""
        
        if related_concepts:
            html += """
        <div class="section">
            <h2>相关概念</h2>
            <div class="related-concepts">
"""
            for related in related_concepts:
                html += f"""
                <div class="related-concept">
                    <strong>{related.get('name', '')}</strong>
                    <p>{related.get('relationship', '')}</p>
                </div>
"""
            html += """
            </div>
        </div>
"""
        
        html += f"""
        <div class="footer">
            <p>报告生成时间：{datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")}</p>
            <p>金融概念分析系统</p>
        </div>
    </div>
    
    <script>
        var chartDom = document.getElementById('radarChart');
        var myChart = echarts.init(chartDom);
        
        var option = {{
            title: {{ text: '特性分析雷达图', left: 'center' }},
            tooltip: {{ trigger: 'item' }},
            radar: {{
                indicator: {radar_dimensions},
                radius: '60%'
            }},
            series: [{{
                type: 'radar',
                data: [{{
                    value: {radar_values},
                    name: '{concept_name}',
                    areaStyle: {{ opacity: 0.3 }}
                }}]
            }}]
        }};
        
        myChart.setOption(option);
        window.addEventListener('resize', function() {{ myChart.resize(); }});
    </script>
</body>
</html>
"""
        
        return html
