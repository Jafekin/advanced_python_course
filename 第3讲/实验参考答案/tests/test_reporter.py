'''
Author        Jiahui Chen 1946847867@qq.com
Date          2026-07-21 16:09:14
LastEditTime  2026-07-24 20:03:37
Description   reporter 模块验收测试：正常路径 + 边界与异常四项

'''
import pytest
import pandas as pd
from sci_analyzer.reporter import generate_report


@pytest.fixture
def report_input():
    df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    stats = {
        "high_correlation_pairs": [("a", "b", 0.99)],
        "t_test": {"t_statistic": 2.5, "p_value": 0.02, "significant": True},
    }
    return df, stats


# ---------- 正常路径 ----------

def test_report_generates_file(report_input, tmp_path):
    df, stats = report_input
    out = tmp_path / "report.md"
    result = generate_report(df, stats, out)
    assert result.exists()
    assert result.stat().st_size > 100


def test_report_contains_sections(report_input, tmp_path):
    df, stats = report_input
    out = tmp_path / "report.md"
    generate_report(df, stats, out)
    content = out.read_text(encoding="utf-8")
    assert "数据概览" in content
    assert "统计分析" in content
    assert "结论" in content


def test_report_empty_stats(tmp_path):
    df = pd.DataFrame({"x": [1, 2]})
    out = tmp_path / "report.md"
    result = generate_report(df, {}, out)
    assert result.exists()


# ---------- 边界与异常验收四项 ----------

# V1：空输入契约——空 DataFrame 不崩，行数显示为 0
def test_report_empty_dataframe(tmp_path):
    df = pd.DataFrame()
    out = tmp_path / "report.md"
    result = generate_report(df, {}, out)
    assert result.exists()
    content = out.read_text(encoding="utf-8")
    assert "0 行" in content


# V2：非法类型输入——list 冒充 DataFrame，抛 TypeError 且信息含 DataFrame
def test_report_rejects_non_dataframe(tmp_path):
    out = tmp_path / "report.md"
    with pytest.raises(TypeError, match="DataFrame"):
        generate_report([{"a": 1}], {"sample_count": 1}, out)


# V3：不修改输入——调用前后 df 内容完全一致
def test_report_does_not_mutate_dataframe(report_input, tmp_path):
    df, stats = report_input
    original = df.copy(deep=True)
    generate_report(df, stats, tmp_path / "report.md")
    pd.testing.assert_frame_equal(df, original)


# V4：输出路径可写性——父目录不存在自动创建；非 .md 抛 ValueError
def test_report_creates_parent_directory(report_input, tmp_path):
    df, stats = report_input
    out = tmp_path / "nested" / "reports" / "report.md"
    result = generate_report(df, stats, out)
    assert result == out
    assert out.exists()


def test_report_rejects_non_markdown_path(report_input, tmp_path):
    df, stats = report_input
    with pytest.raises(ValueError, match=r"\.md"):
        generate_report(df, stats, tmp_path / "report.txt")
