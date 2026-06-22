"""测试：生成器基础功能"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from generator import OralExerciseGenerator, Problem
from problem_types import ProblemType


def test_multiply_generation():
    """测试乘法题目生成"""
    gen = OralExerciseGenerator()
    gen.add_type(ProblemType.MULTIPLY, count=10, a_range=(1, 9), b_range=(1, 9))
    problems = gen.generate_page(0)
    assert len(problems) == 10
    for p in problems:
        assert p.op == "×"
        assert 1 <= p.a <= 9
        assert 1 <= p.b <= 9
        assert p.display_text(False) == f"{p.a} × {p.b} = "
    print("✅ 乘法题目生成测试通过")


def test_divide_generation():
    """测试除法题目生成"""
    gen = OralExerciseGenerator()
    gen.add_type(ProblemType.DIVIDE, count=20, a_range=(10, 99), b_range=(2, 9),
                 with_remainder=True, remainder_ratio=0.8)
    problems = gen.generate_page(0)
    assert len(problems) == 20
    for p in problems:
        assert p.op == "÷"
        assert 10 <= p.a <= 99
        assert 2 <= p.b <= 9
        assert p.quotient is not None
        assert p.a == p.b * p.quotient + (p.remainder or 0)
    print("✅ 除法题目生成测试通过")


def test_mixed_shuffle():
    """测试题型混合打散"""
    gen = OralExerciseGenerator()
    gen.add_type(ProblemType.MULTIPLY, count=5, a_range=(1, 9), b_range=(1, 9))
    gen.add_type(ProblemType.DIVIDE, count=5, a_range=(10, 99), b_range=(2, 9))
    problems = gen.generate_page(0)
    assert len(problems) == 10
    ops = [p.op for p in problems]
    assert ops.count("×") == 5
    assert ops.count("÷") == 5
    # 乘法除法都分散分布
    mul_indices = [i for i, o in enumerate(ops) if o == "×"]
    div_indices = [i for i, o in enumerate(ops) if o == "÷"]
    # 检查是否连续5个全是同一种
    for i in range(5):
        assert not (all(ops[j] == "×" for j in range(i, i+5)))
        assert not (all(ops[j] == "÷" for j in range(i, i+5)))
    print("✅ 题型混合打散测试通过")


def test_display_text():
    """测试显示文本"""
    # 乘法
    p1 = Problem(6, "×", 7)
    assert p1.display_text(False) == "6 × 7 = "
    # 带余数
    p2 = Problem(23, "÷", 5, quotient=4, remainder=3)
    assert p2.display_text(False) == "23 ÷ 5 = "
    # 整除
    p3 = Problem(20, "÷", 4, quotient=5, remainder=0)
    assert p3.display_text(False) == "20 ÷ 4 = "
    print("✅ 显示文本测试通过")


def test_add_sub():
    """测试加法减法"""
    gen = OralExerciseGenerator()
    gen.add_type(ProblemType.ADD, count=5, a_range=(10, 50), b_range=(10, 50))
    gen.add_type(ProblemType.SUB, count=5, a_range=(20, 99), b_range=(10, 50))
    problems = gen.generate_page(0)
    assert len(problems) == 10
    for p in problems:
        if p.op == "+":
            assert p.a + p.b <= 99  # 不会超出两位数太多
        elif p.op == "-":
            assert p.a > p.b
    print("✅ 加法减法测试通过")


if __name__ == "__main__":
    test_multiply_generation()
    test_divide_generation()
    test_mixed_shuffle()
    test_display_text()
    test_add_sub()
    print("\n🎉 所有测试通过！")
