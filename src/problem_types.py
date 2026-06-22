"""题型定义 - 口算练习中支持的所有运算类型"""

from enum import Enum


class ProblemType(Enum):
    """口算题运算类型"""
    ADD = "+"
    SUB = "-"
    MULTIPLY = "×"
    DIVIDE = "÷"

    @property
    def symbol(self):
        return self.value
