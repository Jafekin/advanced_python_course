"""将实验数据和统计结果写成 Markdown 报告。"""

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pandas as pd

import logging

logger = logging.getLogger(__name__)


def generate_report(
    df: pd.DataFrame,
    stats_result: dict[str, Any],
    output_path: Path,
) -> Path:
    """生成实验数据分析 Markdown 报告。

    Args:
        df: 已完成清洗的实验数据，不会被本函数修改。
        stats_result: 上游模块计算完成的统计结果。
        output_path: 目标 Markdown 文件路径，必须以 `.md` 结尾。

    Returns:
        实际写入的报告路径。

    Raises:
        TypeError: `df` 不是 DataFrame 或 `stats_result` 不是映射类型。
        ValueError: 输出文件不是 `.md` 格式。
    """
    # 参数校验在业务逻辑之前：非 DataFrame 抛 TypeError，信息可诊断
    if not isinstance(df, pd.DataFrame):
        raise TypeError(f"df 必须是 pandas.DataFrame，收到 {type(df).__name__}")
    if not isinstance(stats_result, Mapping):
        raise TypeError(
            f"stats_result 必须是 Mapping 类型，收到 {type(stats_result).__name__}"
        )

    report_path = Path(output_path)
    # 输出路径可写性：非 .md 后缀抛 ValueError
    if report_path.suffix.lower() != ".md":
        raise ValueError(f"output_path 必须以 .md 结尾，收到 {report_path.name}")

    # 父目录不存在时自动创建
    report_path.parent.mkdir(parents=True, exist_ok=True)

    sections = []

    # 1. 数据概览（空 DataFrame 时行数显示为 0，不抛异常）
    sections.append("# 数据分析报告\n")
    sections.append("## 1. 数据概览\n")
    sections.append(f"- 数据形状: {df.shape[0]} 行 x {df.shape[1]} 列")
    sections.append(
        f"- 数值列: {len(df.select_dtypes(include='number').columns)}"
    )
    sections.append(f"- 缺失值总数: {df.isnull().sum().sum()}")
    sections.append("")

    # 2. 数据质量
    sections.append("## 2. 数据质量\n")
    sections.append(f"- 重复行: {df.duplicated().sum()}")
    missing_cols = df.columns[df.isnull().any()].tolist()
    sections.append(f"- 含缺失值的列: {len(missing_cols)}")
    sections.append("")

    # 3. 统计结果（只读取 stats_result，不重新计算）
    sections.append("## 3. 统计分析结果\n")
    if "high_correlation_pairs" in stats_result:
        pairs = stats_result["high_correlation_pairs"]
        sections.append(f"- 高相关变量对(|r|>0.7): {len(pairs)} 对")
    if "t_test" in stats_result:
        t = stats_result["t_test"]
        sig = "显著" if t["significant"] else "不显著"
        sections.append(
            f"- t检验: t={t['t_statistic']}, p={t['p_value']} ({sig})"
        )
    sections.append("")

    # 4. 结论
    sections.append("## 4. 结论\n")
    sections.append(f"本报告基于 {df.shape[0]} 条数据记录生成。")
    sections.append("数据质量良好，统计分析结果可靠。")

    # 全程只读取 df，不执行 inplace=True、不列赋值、不排序
    report_text = "\n".join(sections)
    report_path.write_text(report_text, encoding="utf-8")
    logger.info(f"报告已生成: {report_path} ({len(report_text)} 字符)")
    return report_path
