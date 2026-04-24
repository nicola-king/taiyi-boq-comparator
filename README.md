# 太一工程量清单对比工具

> **版本**: 1.0.0 | **类型**: 工程变更必备工具

## 快速开始

```bash
pip install taiyi-boq-comparator
```

```python
from taiyi_boq_comparator import BOQComparator

comparator = BOQComparator()

# 加载三个清单
bill1 = comparator.load_pdf("清单1.pdf")
bill2 = comparator.load_pdf("清单2.pdf")
bill3 = comparator.load_pdf("清单3.pdf")

# 对比分析
results = comparator.compare(bill1, bill2, bill3)

# 生成报告
report = comparator.generate_report(results, "对比报告.md")
print(report)
```

## 对比维度

| 对比项 | 说明 |
|--------|------|
| 编码相同名称不同 | 项目编码一致，名称描述不同 |
| 名称相同特征不同 | 项目名称一致，项目特征不同 |
| 名称相同单价不同 | 项目名称一致，综合单价不同 |
| 清单独有项目 | 某个清单独有的项目 |

## 功能

- ✅ PDF 自动解析
- ✅ 三清单同时对比
- ✅ 差异自动分类
- ✅ Markdown 报告生成

## 许可

MIT License
