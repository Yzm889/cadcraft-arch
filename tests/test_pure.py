"""纯几何/工具函数回归：不启动 cadcraft-cli，可在 GitHub Actions 跑。

覆盖图幅几何、说明/会签栏归一化、文本折行、打印线宽表、PDF 合并。
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from aa_lib import (  # noqa: E402
    PLOT_STYLE_PATH,
    _sheet_notes,
    _sheet_signatures,
    _wrap_text,
    load_plot_style,
    merge_pdf_files,
    sheet_layout,
)


def main() -> int:
    lay = sheet_layout("A3", 100)
    assert (lay["sheet_w"], lay["sheet_h"]) == (42000.0, 29700.0)
    assert (lay["inner_w"], lay["inner_h"]) == (39000.0, 28700.0)
    assert sheet_layout("A4", 50)["sheet_w"] == 14850.0

    assert _sheet_notes("一\n\n二\n") == ["一", "二"]
    assert _sheet_notes(["a", " ", "b"]) == ["a", "b"]
    assert _sheet_notes(None) == []
    assert _sheet_signatures(["建筑,严,2026-11-25"]) == [
        ("建筑", "严", "2026-11-25")]
    assert _sheet_signatures(["建筑~严~2026-11-25"]) == [
        ("建筑", "严", "2026-11-25")]
    assert _sheet_signatures([{"role": "结构", "name": "李", "date": "x"}]) == [
        ("结构", "李", "x")]
    assert _sheet_signatures([]) == []

    assert _wrap_text("甲乙丙", 3.0 * 100.0, 100.0) == ["甲乙丙"]
    assert _wrap_text("甲乙丙", 2.0 * 100.0, 100.0) == ["甲乙", "丙"]
    assert _wrap_text("abc", 3.0 * 100.0, 100.0) == ["abc"]

    style = load_plot_style()
    assert style["layers"]["AA-WALL"] == 0.35
    assert style["min_mm"] == 0.20
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "plot.json"
        p.write_text('{"layers":{"X":0.5},"min_mm":0.3}', encoding="utf-8")
        assert load_plot_style(p)["layers"]["X"] == 0.5
        assert load_plot_style(p)["min_mm"] == 0.3
        p.write_text('{"layers":{"X":"bad"}}', encoding="utf-8")
        try:
            load_plot_style(p)
        except Exception as e:
            assert "不是数字" in str(e), e
        else:
            raise AssertionError("坏线宽应被拒绝")
    assert PLOT_STYLE_PATH.name == "plot_style.json"

    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError:
        print("PASS test_pure (PDF 合并跳过：无 pypdf)")
        return 0
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        paths = []
        for i in range(2):
            out = d / ("p%d.pdf" % i)
            w = PdfWriter()
            w.add_blank_page(width=595, height=842)
            with out.open("wb") as f:
                w.write(f)
            w.close()
            paths.append(out)
        merged = merge_pdf_files(paths, d / "book.pdf")
        assert merged["pages"] == 2 and merged["bytes"] > 0, merged
        assert len(PdfReader(str(d / "book.pdf")).pages) == 2

    print("PASS test_pure")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
