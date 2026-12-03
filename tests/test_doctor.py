"""环境自检回归：doctor 必须能跑、硬依赖全 OK、版本一致、可选依赖有明确状态。"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCTOR = ROOT / "tools" / "doctor.py"


def main() -> int:
    proc = subprocess.run(
        [sys.executable, str(DOCTOR), "--json"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    assert proc.returncode == 0, (proc.stdout[-1500:], proc.stderr[-1500:])
    data = json.loads(proc.stdout)
    assert data["ok"] is True, data
    assert data["hard_fail"] == 0, data

    by_name = {c["name"]: c for c in data["checks"]}
    for name in ("python", "cadcraft-cli", "version", "PIL", "pypdf"):
        assert name in by_name, sorted(by_name)
    for name in ("python", "cadcraft-cli", "version"):
        assert by_name[name]["ok"], by_name[name]
        assert by_name[name]["hard"] is True, by_name[name]
    for name in ("PIL", "pypdf"):
        assert by_name[name]["hard"] is False, by_name[name]

    print("PASS test_doctor (版本一致；可选依赖 PIL=%s pypdf=%s)"
          % (by_name["PIL"]["ok"], by_name["pypdf"]["ok"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
