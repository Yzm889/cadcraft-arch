"""教程示例回归：docs/教程 里的命令必须仍然能跑通（防文档腐烂）。

校验链：
  1. `python tools/tour.py --out-dir <临时目录>` 六章全部 OK；
  2. 每章声明的产物（DXF/PNG）真实存在且非空；
  3. 04 章 M-DIM 数量与文档写的一致（dims=20，locate/thickness/coords 各命中）；
  4. 06 章 audit 硬指标 count=0 / errors=0 / corner_gap=0；
  5. 产物写临时目录，不污染 samples/tour。
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOUR = ROOT / "tools" / "tour.py"


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="aa_tour_"))
    try:
        proc = subprocess.run(
            [sys.executable, str(TOUR), "--out-dir", str(tmp)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        assert proc.returncode == 0, (proc.stdout[-2000:], proc.stderr[-2000:])
        assert proc.stdout.count("OK ") == 6, proc.stdout

        report_path = tmp / "tour_report.json"
        assert report_path.exists(), "缺少 tour_report.json"
        report = json.loads(report_path.read_text(encoding="utf-8"))
        chapters = report["chapters"]
        assert set(chapters) == {
            "01-quickstart", "02-plan", "03-vertical",
            "04-dim", "05-openings", "06-output",
        }, sorted(chapters)

        for key, info in chapters.items():
            dxf = Path(info["dxf"])
            assert dxf.exists() and dxf.stat().st_size > 1024, (key, dxf)
        png = Path(chapters["06-output"]["png"])
        assert png.exists() and png.stat().st_size > 2048, png

        show03 = [s for s in report["steps"]
                  if s.get("chapter") == "03-vertical" and "components" in s][-1]
        kinds03 = {c.get("attrs", {}).get("type") for c in show03["components"]}
        for k in ("ELEVATOR", "RAMP", "BALCONY"):
            assert k in kinds03, (k, sorted(kinds03))

        dims = chapters["04-dim"]["dims"]
        assert dims["dims"] == 20, dims
        assert dims["locate"] == 6 and dims["thickness"] == 4 and dims["coords"] == 4, dims
        assert dims["layer"] == "AA-DIM" and dims["style"] == "AA-DIM", dims

        audit = chapters["06-output"]["audit"]
        assert audit["count"] == 0 and audit["errors"] == 0, audit
        assert audit["corner_gap"] == 0, audit

        print("PASS test_tour (6 章；dims=%d；corner_gap=%d)"
              % (dims["dims"], audit["corner_gap"]))
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
