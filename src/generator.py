#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""核心生成器 - 口算题生成与 PDF 输出"""

from dataclasses import dataclass, field
from typing import Optional
import random
from pathlib import Path
import sys

# 确保能导入同目录下的模块
_src_dir = Path(__file__).resolve().parent
if str(_src_dir) not in sys.path:
    sys.path.insert(0, str(_src_dir))

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
except ImportError:
    A4 = None
    canvas = None
    pdfmetrics = None
    TTFont = None

# 导入同目录下的模块（绝对导入）
from problem_types import ProblemType
from layouts import PageLayout


@dataclass
class ProblemRule:
    """单道题目的生成规则"""
    problem_type: ProblemType
    count: int
    a_min: int = 1
    a_max: int = 9
    b_min: int = 1
    b_max: int = 9
    # 除法特有
    with_remainder: bool = True  # 除法是否带余数（False=仅整除，True=混合）
    remainder_ratio: float = 0.8  # 带余数题目的比例（0~1）


@dataclass
class Problem:
    """一道口算题"""
    a: int
    op: str
    b: int
    quotient: Optional[int] = None  # 除法结果
    remainder: Optional[int] = None  # 除法余数

    def display_text(self, show_answer: bool = False) -> str:
        """返回显示文本"""
        base = f"{self.a} {self.op} {self.b} = "
        if show_answer and self.op == ProblemType.DIVIDE.symbol:
            if self.remainder and self.remainder != 0:
                return f"{base}{self.quotient}...{self.remainder}"
            elif self.quotient is not None:
                return f"{base}{self.quotient}"
        return base


class OralExerciseGenerator:
    """口算练习题生成器"""

    FONT_PATHS = [
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/PingFang.ttc",
    ]

    def __init__(self, layout: Optional[PageLayout] = None):
        self.layout = layout or PageLayout()
        self.rules: list[ProblemRule] = []
        self._font_name = "STHeiti"
        self._register_font()

    def _register_font(self):
        """注册中文字体"""
        if not all([A4, pdfmetrics, TTFont]):
            return
        for fp in self.FONT_PATHS:
            try:
                pdfmetrics.registerFont(TTFont(self._font_name, fp))
                return
            except (OSError, ValueError):
                continue

    def add_type(
        self,
        problem_type: ProblemType,
        count: int,
        a_range: tuple = (1, 9),
        b_range: tuple = (1, 9),
        with_remainder: bool = True,
        remainder_ratio: float = 0.8,
    ):
        """添加一种题型"""
        self.rules.append(ProblemRule(
            problem_type=problem_type,
            count=count,
            a_min=a_range[0], a_max=a_range[1],
            b_min=b_range[0], b_max=b_range[1],
            with_remainder=with_remainder,
            remainder_ratio=remainder_ratio,
        ))

    def _generate_one(self, pr: random.Random, rule: ProblemRule) -> Problem:
        """根据规则生成一道题"""
        if rule.problem_type == ProblemType.MULTIPLY:
            a = pr.randint(rule.a_min, rule.a_max)
            b = pr.randint(rule.b_min, rule.b_max)
            return Problem(a, rule.problem_type.symbol, b)

        elif rule.problem_type == ProblemType.DIVIDE:
            divisor = pr.randint(rule.b_min, rule.b_max)
            has_remainder = pr.random() < rule.remainder_ratio

            if not has_remainder or not rule.with_remainder:
                # 整除
                max_q = min(rule.a_max, 99 // divisor)
                if max_q < max(rule.a_min // divisor, 1):
                    max_q = max(rule.a_min // divisor, 1)
                quotient = pr.randint(max(rule.a_min // divisor, 1), max(max_q, 1))
                dividend = divisor * quotient
                while dividend < rule.a_min or dividend > rule.a_max:
                    quotient = pr.randint(1, max_q)
                    dividend = divisor * quotient
                return Problem(dividend, rule.problem_type.symbol, divisor,
                               quotient=quotient)
            else:
                # 带余数
                max_remainder = divisor - 1
                if max_remainder < 1:
                    max_remainder = 1
                remainder = pr.randint(1, max_remainder)
                max_quotient = (rule.a_max - remainder) // divisor
                if max_quotient < 1:
                    max_quotient = 1
                quotient = pr.randint(1, max_quotient)
                dividend = divisor * quotient + remainder
                while dividend < rule.a_min or dividend > rule.a_max:
                    quotient = pr.randint(1, max_quotient)
                    dividend = divisor * quotient + remainder
                return Problem(dividend, rule.problem_type.symbol, divisor,
                               quotient=quotient, remainder=remainder)

        elif rule.problem_type == ProblemType.ADD:
            while True:
                a = pr.randint(rule.a_min, rule.a_max)
                b = pr.randint(rule.b_min, rule.b_max)
                if a + b <= rule.a_max:
                    break
            return Problem(a, rule.problem_type.symbol, b)

        elif rule.problem_type == ProblemType.SUB:
            while True:
                a = pr.randint(rule.a_min, rule.a_max)
                b = pr.randint(rule.b_min, min(rule.b_max, a - 1))
                if a - b >= rule.a_min:
                    break
            return Problem(a, rule.problem_type.symbol, b)

        raise ValueError(f"Unknown problem type: {rule.problem_type}")

    def generate_page(self, page_idx: int) -> list[Problem]:
        """生成单页题目（已打散）"""
        pr = random.Random(42 + page_idx * 1000)
        page_problems = []

        # 如果强制页数，则每页生成 layout.problems_per_page 道题
        if hasattr(self, '_force_pages'):
            total_per_page = self.layout.problems_per_page
            # 重新分配每页各题型的数量
            base = total_per_page // len(self.rules) if self.rules else 0
            extra = total_per_page % len(self.rules) if self.rules else 0
            for i, rule in enumerate(self.rules):
                rule_count = base + (1 if i < extra else 0)
                for _ in range(rule_count):
                    page_problems.append(self._generate_one(pr, rule))
        else:
            for rule in self.rules:
                for _ in range(rule.count):
                    page_problems.append(self._generate_one(pr, rule))

        pr.shuffle(page_problems)
        return page_problems

    def generate_all(self) -> list[Problem]:
        """生成所有页面题目"""
        all_problems = []
        pages = self._total_pages()
        for page_idx in range(pages):
            all_problems.extend(self.generate_page(page_idx))
        return all_problems

    def _total_pages(self) -> int:
        total = sum(r.count for r in self.rules)
        if total == 0:
            return 0
        if hasattr(self, '_force_pages'):
            return self._force_pages
        return (total + self.layout.problems_per_page - 1) // self.layout.problems_per_page
        return (total + self.layout.problems_per_page - 1) // self.layout.problems_per_page

    def generate_pdf(self, output_path: str, pages: Optional[int] = None,
                     show_answer: bool = False):
        """生成 PDF 文件"""
        if not all([A4, canvas]):
            print("reportlab 未安装，请先运行: pip install reportlab")
            return

        if pages is not None:
            self._force_pages = pages

        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)

        c = canvas.Canvas(str(output), pagesize=A4)
        width, height = A4
        pt_per_mm = self.layout.pt_per_mm

        all_problems = self.generate_all()
        num_pages = (len(all_problems) + self.layout.problems_per_page - 1) // self.layout.problems_per_page

        start_y = height - self.layout.header_space - self.layout.margin

        for page_idx in range(num_pages):
            c.setFont(self._font_name, self.layout.font_size_title)
            c.drawCentredString(width / 2, height - self.layout.header_space / 2,
                                f"口算练习 第{page_idx + 1}页")

            page_start = page_idx * self.layout.problems_per_page
            page_end = min(page_start + self.layout.problems_per_page, len(all_problems))
            page_problems = all_problems[page_start:page_end]

            for row in range(self.layout.problems_per_row):
                for col in range(self.layout.problems_per_col):
                    idx = row * self.layout.problems_per_col + col
                    if idx >= len(page_problems):
                        continue
                    prob = page_problems[idx]
                    c.setFont(self._font_name, self.layout.font_size_body)
                    x = self.layout.margin + col * self.layout.col_width + self.layout.col_gap
                    y = start_y - row * self.layout.row_height
                    c.drawString(x, y, prob.display_text(show_answer))

            c.setFont(self._font_name, self.layout.font_size_footer)
            footer_y = self.layout.margin / 2 + self.layout.footer_space / 2 - 5 * pt_per_mm
            c.drawCentredString(width / 2, footer_y,
                               "计算耗时：______分______秒    正确：______题        错：______题")

            if page_idx < num_pages - 1:
                c.showPage()

        c.save()
        print(f"PDF 已生成: {output_path}")
        print(f"共 {num_pages} 页，{len(all_problems)} 道题（每页 {self.layout.problems_per_col} 列×{self.layout.problems_per_row} 行 = {self.layout.problems_per_page} 题）")


def main():
    """默认示例：50道一位数乘法 + 50道两位数÷一位数"""
    gen = OralExerciseGenerator()
    gen.add_type(
        ProblemType.MULTIPLY, count=50,
        a_range=(1, 9), b_range=(1, 9),
    )
    gen.add_type(
        ProblemType.DIVIDE, count=50,
        a_range=(10, 99), b_range=(2, 9),
        with_remainder=True,
        remainder_ratio=0.8,
    )
    gen.generate_pdf("output/exercises.pdf", pages=100)


if __name__ == "__main__":
    main()
