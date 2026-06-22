#!/usr/bin/env python3
"""命令行工具 - 通过命令行参数生成口算练习题"""

import argparse
import sys
from pathlib import Path

_script_dir = Path(__file__).resolve().parent
_src_dir = _script_dir / "src"
if str(_src_dir) not in sys.path:
    sys.path.insert(0, str(_src_dir))

from generator import OralExerciseGenerator, ProblemType


def parse_range(s: str):
    """解析形如 '1-9' 的范围字符串"""
    parts = s.split("-")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError(f"范围格式错误，应为 'min-max'，如 '1-9'")
    return int(parts[0]), int(parts[1])


def main():
    parser = argparse.ArgumentParser(
        description="口算练习题 PDF 生成器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 默认：50道一位数乘法 + 50道两位数÷一位数（含整除和带余数）
  python cli.py

  # 全部是乘法（一位数×一位数）
  python cli.py --types mul --counts 100 --mul-ranges 1-9 1-9

  # 乘法和除法各50道
  python cli.py --types mul div --counts 50 50 --mul-ranges 1-9 1-9 --div-ranges 10-99 2-9 --div-mode both

  # 指定输出路径和页数
  python cli.py --output output/my_exercises.pdf --pages 50
        """,
    )

    parser.add_argument("--types", type=str, default="mul,div",
                        help="题型列表，逗号分隔（mul/div/add/sub），默认 'mul,div'")
    parser.add_argument("--counts", type=int, nargs="+", default=[50, 50],
                        help="各题型每页的题目数量，默认 50 50")
    parser.add_argument("--pages", type=int, default=100,
                        help="生成页数，默认 100")
    parser.add_argument("--output", type=str, default="output/exercises.pdf",
                        help="输出 PDF 路径，默认 output/exercises.pdf")
    parser.add_argument("--show-answer", action="store_true",
                        help="显示答案（默认不显示）")

    parser.add_argument("--mul-ranges", type=str, nargs=2, default=["1-9", "1-9"],
                        help="乘法数字范围，如 '1-9 1-9'，默认 '1-9 1-9'")
    parser.add_argument("--div-ranges", type=str, nargs=2, default=["10-99", "2-9"],
                        help="除法数字范围，如 '10-99 2-9'，默认 '10-99 2-9'")
    parser.add_argument("--div-mode", type=str, choices=["exact", "remainder", "both"],
                        default="both",
                        help="除法模式：exact(仅整除)、remainder(仅带余数)、both(混合)，默认 both")
    parser.add_argument("--add-ranges", type=str, nargs=2, default=["10-99", "10-99"],
                        help="加法数字范围，默认 '10-99 10-99'")
    parser.add_argument("--sub-ranges", type=str, nargs=2, default=["20-99", "10-99"],
                        help="减法数字范围，默认 '20-99 10-99'")

    args = parser.parse_args()

    type_map = {
        "mul": ProblemType.MULTIPLY,
        "div": ProblemType.DIVIDE,
        "add": ProblemType.ADD,
        "sub": ProblemType.SUB,
    }
    types = [type_map[t.strip().lower()] for t in args.types.split(",")]

    if len(types) != len(args.counts):
        parser.error(f"题型数量({len(types)})与题目数量参数数量({len(args.counts)})不匹配")

    def parse_ranges(ranges):
        return [(int(r.split("-")[0]), int(r.split("-")[1])) for r in ranges]

    gen = OralExerciseGenerator()

    for i, ptype in enumerate(types):
        count = args.counts[i]

        if ptype == ProblemType.MULTIPLY:
            a_r, b_r = parse_ranges(args.mul_ranges)
            gen.add_type(ptype, count, a_range=a_r, b_range=b_r)
        elif ptype == ProblemType.DIVIDE:
            a_r, b_r = parse_ranges(args.div_ranges)
            if args.div_mode == "exact":
                gen.add_type(ptype, count, a_range=a_r, b_range=b_r, with_remainder=False)
            elif args.div_mode == "remainder":
                gen.add_type(ptype, count, a_range=a_r, b_range=b_r, with_remainder=True, remainder_ratio=1.0)
            else:
                gen.add_type(ptype, count, a_range=a_r, b_range=b_r, with_remainder=True, remainder_ratio=0.8)
        elif ptype == ProblemType.ADD:
            a_r, b_r = parse_ranges(args.add_ranges)
            gen.add_type(ptype, count, a_range=a_r, b_range=b_r)
        elif ptype == ProblemType.SUB:
            a_r, b_r = parse_ranges(args.sub_ranges)
            gen.add_type(ptype, count, a_range=a_r, b_range=b_r)

    gen.generate_pdf(args.output, pages=args.pages, show_answer=args.show_answer)


if __name__ == "__main__":
    main()
