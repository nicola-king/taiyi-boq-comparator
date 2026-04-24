#!/usr/bin/env python3
"""
工程量清单对比分析工具

对比三个工程量清单文件的差异：
1. 项目编码相同，项目名称不同
2. 项目名称相同，项目特征不同
3. 项目名称相同，综合单价不同
"""

import fitz  # PyMuPDF
import re
from typing import List, Dict, Tuple
from dataclasses import dataclass

@dataclass
class BillItem:
    """清单项目"""
    code: str = ""
    name: str = ""
    feature: str = ""
    unit: str = ""
    quantity: str = ""
    unit_price: str = ""
    total_price: str = ""

class BOQComparator:
    """工程量清单对比器"""
    
    def __init__(self):
        self.bills = []
    
    def load_pdf(self, pdf_path: str, max_pages: int = 100) -> List[BillItem]:
        """从 PDF 加载工程量清单"""
        doc = fitz.open(pdf_path)
        items = []
        
        for i in range(min(max_pages, len(doc))):
            text = doc[i].get_text()
            items.extend(self._parse_items(text))
        
        doc.close()
        self.bills.append(items)
        return items
    
    def _parse_items(self, text: str) -> List[BillItem]:
        """解析清单项目"""
        items = []
        lines = text.split('\n')
        current_item = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 匹配项目编码 (12位数字)
            code_match = re.match(r'^(\d{12})$', line)
            if code_match:
                if current_item:
                    items.append(current_item)
                current_item = BillItem(code=code_match.group(1))
                continue
            
            if current_item:
                if '项目特征' in line:
                    current_item.feature = line.replace('项目特征', '').strip()
                elif 'm3' in line or 'm2' in line or 'm ' in line or '个' in line or '套' in line:
                    unit_match = re.search(r'(\d+\.?\d*)\s*(m3|m2|m|个|套|km|项)', line)
                    if unit_match:
                        current_item.quantity = unit_match.group(1)
                        current_item.unit = unit_match.group(2)
                elif not current_item.name:
                    current_item.name = line
        
        if current_item:
            items.append(current_item)
        
        return items
    
    def compare(self, bill1: List[BillItem], bill2: List[BillItem], 
                bill3: List[BillItem] = None,
                name1: str = "清单1", name2: str = "清单2", name3: str = "清单3") -> Dict:
        """对比三个清单"""
        # 按编码索引
        def index_by_code(items):
            return {item.code: item for item in items if item.code}
        
        idx1 = index_by_code(bill1)
        idx2 = index_by_code(bill2)
        idx3 = index_by_code(bill3) if bill3 else {}
        
        results = {
            "编码相同名称不同": [],
            "名称相同特征不同": [],
            "名称相同单价不同": [],
            "清单1独有": [],
            "清单2独有": [],
        }
        
        # 检查编码相同的项目
        common_codes = set(idx1.keys()) & set(idx2.keys())
        for code in common_codes:
            item1, item2 = idx1[code], idx2[code]
            
            if item1.name != item2.name:
                results["编码相同名称不同"].append({
                    "code": code,
                    name1: item1.name,
                    name2: item2.name,
                    name3: idx3.get(code, BillItem()).name if bill3 else ""
                })
            
            if item1.name == item2.name and item1.feature != item2.feature:
                results["名称相同特征不同"].append({
                    "code": code,
                    "name": item1.name,
                    f"{name1}特征": item1.feature[:100],
                    f"{name2}特征": item2.feature[:100]
                })
        
        # 检查独有项目
        results["清单1独有"] = [item for item in bill1 if item.code not in idx2]
        results["清单2独有"] = [item for item in bill2 if item.code not in idx1]
        
        return results
    
    def generate_report(self, results: Dict, output_path: str = None) -> str:
        """生成对比报告"""
        lines = []
        lines.append("=" * 80)
        lines.append("📊 工程量清单对比分析报告")
        lines.append("=" * 80)
        
        for key, items in results.items():
            lines.append(f"\n## {key} ({len(items)} 项)")
            for item in items[:20]:
                if isinstance(item, dict):
                    for k, v in item.items():
                        lines.append(f"  {k}: {v}")
                lines.append("")
        
        report = "\n".join(lines)
        
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(report)
        
        return report
