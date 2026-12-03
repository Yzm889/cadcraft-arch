"""环境自检：Python / CADCraft CLI / 可选依赖 / 版本一致性。

硬依赖（Python 版本、cadcraft-cli、README 与 SERVER_INFO 版本一致）不满足时退出码 1；
可选依赖（Pillow、pypdf）缺失只提示，不算失败。

用法：
    python tools/doctor.py          人类可读
    python tools/doctor.py --json   机器可读（CI / Agent）
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

MIN_PY = (3, 11)


def check_python() -> dict:
    ok = sys.version_info[:2] >= MIN_PY
    return {"name": "python", "ok": ok, "hard": True,
            "detail": "%s.%s.%s" % sys.version_info[:3],
            "hint": "" if ok else "需要 Python %d.%d+" % MIN_PY}


def check_cli() -> dict:
    try:
        from aa_lib import find_cli  # noqa: E402
        cli = find_cli()
    except Exception as exc:  # noqa: BLE001
        return {"name": "cadcraft-cli", "ok": False, "hard": True,
                "detail": str(exc)[:160],
                "hint": "安装 CADCraft 或设 CADCRAFT_CLI 指向 cadcraft-cli.exe"}
    try:
        out = subprocess.run([cli, "--version"], capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=20)
        ver = (out.stdout or out.stderr).strip().splitlines()
        detail = ver[0] if ver else "unknown"
        ok = out.returncode == 0
    except Exception as exc:  # noqa: BLE001
        return {"name": "cadcraft-cli", "ok": False, "hard": True,
                "detail": str(exc)[:160], "hint": "确认 CLI 可执行"}
    return {"name": "cadcraft-cli", "ok": ok, "hard": True,
            "detail": "%s (%s)" % (detail, cli),
            "hint": "" if ok else "CLI 存在但 --version 失败"}


def check_optional() -> list[dict]:
    out = []
    for mod, purpose in (
        ("PIL", "PNG 按图层线宽补粗（缺了不补线宽，仍出图）"),
        ("pypdf", "export-set --merge-pdf 多页合并（缺了该子功能不可用）"),
    ):
        try:
            __import__(mod)
            ok, detail = True, "已安装"
        except ImportError:
            ok, detail = False, "未安装"
        out.append({"name": mod, "ok": ok, "hard": False, "detail": detail,
                    "hint": "" if ok else "%s：pip install -r requirements-optional.txt" % purpose})
    return out


def check_version() -> dict:
    try:
        from check_version import version_mismatch  # noqa: E402
        msg = version_mismatch()
    except Exception as exc:  # noqa: BLE001
        return {"name": "version", "ok": False, "hard": True,
                "detail": str(exc)[:160], "hint": "检查 tools/check_version.py"}
    return {"name": "version", "ok": not msg, "hard": True,
            "detail": msg or "README 与 MCP SERVER_INFO 一致",
            "hint": "" if not msg else "同步 README「现状」版本与 aa_mcp.SERVER_INFO"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="cadcraft-arch 环境自检")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args(argv)

    checks = [check_python(), check_cli(), check_version(), *check_optional()]
    hard_fail = [c for c in checks if c["hard"] and not c["ok"]]
    result = {"ok": not hard_fail, "hard_fail": len(hard_fail), "checks": checks}

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for c in checks:
            mark = "OK  " if c["ok"] else ("FAIL" if c["hard"] else "WARN")
            print("[%s] %-14s %s" % (mark, c["name"], c["detail"]))
            if c["hint"]:
                print("       -> %s" % c["hint"])
        print("\n%s" % ("环境就绪" if result["ok"] else "有硬依赖未满足，见上"))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
