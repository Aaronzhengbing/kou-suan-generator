"""排版引擎 - 处理页面布局、行高、列宽等"""

from dataclasses import dataclass


@dataclass
class PageLayout:
    """页面排版参数"""
    page_width: float = 595.28    # A4 宽度 (pt)
    page_height: float = 841.89   # A4 高度 (pt)
    margin: float = 22.68         # 8mm
    problems_per_col: int = 4
    problems_per_row: int = 25
    header_space: float = 80.24   # 28pt ≈ 28mm (页眉区域)
    footer_space: float = 34.02   # 12pt ≈ 12mm (页脚区域)
    font_size_title: int = 24     # 页眉字号
    font_size_body: float = 10.5  # 题目字号
    font_size_footer: int = 10    # 页脚字号
    col_gap: float = 5.67         # 2mm

    @property
    def pt_per_mm(self):
        return 72 / 25.4

    @property
    def usable_width(self):
        return self.page_width - 2 * self.margin

    @property
    def usable_height(self):
        return self.page_height - 2 * self.margin

    @property
    def content_height(self):
        return self.usable_height - self.header_space - self.footer_space

    @property
    def col_width(self):
        return self.usable_width / self.problems_per_col

    @property
    def row_height(self):
        return self.content_height / self.problems_per_row

    @property
    def problems_per_page(self):
        return self.problems_per_col * self.problems_per_row


# 默认布局（A4，4列×25行）
DEFAULT_LAYOUT = PageLayout()
