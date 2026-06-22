# 口算练习生成器

一个用于生成小学数学口算练习题 PDF 的工具。

## 快速开始

```bash
# 安装依赖
pip install reportlab

# 使用命令行生成（默认：50道一位数乘法 + 50道两位数÷一位数，100页）
python3 -m src.cli

# 生成5页
python3 -m src.cli --pages 5

# 自定义题型
python3 -m src.cli --types mul div --counts 50 50 \
  --mul-ranges 1-9 1-9 \
  --div-ranges 10-99 2-9 \
  --div-mode both \
  --pages 100 \
  --output output/练习题.pdf

# 全部是乘法（一位数×一位数，100题/页）
python3 -m src.cli --types mul --counts 100 --mul-ranges 1-9 1-9

# 加法+减法
python3 -m src.cli --types add sub --counts 50 50 \
  --add-ranges 10-99 10-99 \
  --sub-ranges 20-99 10-99

# 显示答案
python3 -m src.cli --show-answer
```

## Python API

```python
from src import OralExerciseGenerator, ProblemType

gen = OralExerciseGenerator()

# 添加乘法题型
gen.add_type(
    ProblemType.MULTIPLY,
    count=50,
    a_range=(1, 9),
    b_range=(1, 9),
)

# 添加除法题型
gen.add_type(
    ProblemType.DIVIDE,
    count=50,
    a_range=(10, 99),
    b_range=(2, 9),
    with_remainder=True,
    remainder_ratio=0.8,  # 80% 带余数，20% 整除
)

gen.generate_pdf("output/exercises.pdf", pages=100)
```

## 命令行参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--types` | 题型列表（mul/div/add/sub） | `mul,div` |
| `--counts` | 各题型每页题数 | `50 50` |
| `--pages` | 生成页数 | `100` |
| `--output` | 输出文件路径 | `output/exercises.pdf` |
| `--show-answer` | 显示答案 | 不显示 |
| `--mul-ranges` | 乘法数字范围（a b） | `1-9 1-9` |
| `--div-ranges` | 除法数字范围（a b） | `10-99 2-9` |
| `--div-mode` | 除法模式（exact/remainder/both） | `both` |
| `--add-ranges` | 加法数字范围 | `10-99 10-99` |
| `--sub-ranges` | 减法数字范围 | `20-99 10-99` |

## 项目结构

```
口算练习生成器/
├── README.md              # 使用说明
├── pyproject.toml         # 项目配置
├── templates/
│   └── config.yaml        # 预设配置文件
├── output/                # PDF 输出目录
│   └── exercises.pdf
├── src/
│   ├── __init__.py
│   ├── __main__.py        # python -m src 入口
│   ├── cli.py             # 命令行工具
│   ├── generator.py       # 核心生成器
│   ├── problem_types.py   # 题型定义
│   └── layouts.py         # 排版引擎
├── tests/
│   └── test_generator.py  # 单元测试
└── .gitignore
```

## 题型参数说明

### 乘法 (`mul`)
- `a_range`: 第一个乘数范围
- `b_range`: 第二个乘数范围
- 示例：`--mul-ranges 1-9 1-9` 表示一位数×一位数

### 除法 (`div`)
- `a_range`: 被除数范围
- `b_range`: 除数范围
- `div-mode`:
  - `exact`：仅整除
  - `remainder`：仅带余数
  - `both`：混合（默认，80% 带余数 + 20% 整除）

### 加法/减法 (`add`/`sub`)
- `a_range`/`b_range`: 两个操作数范围
