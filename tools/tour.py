"""教程示例生成器：按 docs/教程 的章节顺序，用真实 CLI 命令生成示例图与出图。

用途：
  1. 教程里出现的每条命令都先在这里跑通，写文档时直接引用真实输出，防"文档撒谎"。
  2. 给新人一条按顺序跑的自检路径（比读 58KB README 快）。
  3. 回归时可用 tests/test_tour.py 断言每章仍能跑通（防文档腐烂）。

运行：
    python tools/tour.py            # 生成 samples/tour/
    python tools/tour.py --list     # 只列章节，不生成
产物：
    samples/tour/01_quickstart.*    快速开始
    samples/tour/02_plan.*          平面构件
    samples/tour/03_vertical.*      电梯/坡道/阳台
    samples/tour/04_dim.*           尺寸标注 M-DIM
    samples/tour/05_openings.*      组合门窗 / 转角窗
    samples/tour/06_output.*        图框 + 出图 + 审计
    samples/tour/tour_report.json   全部步骤的 CLI 回读结果
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "samples" / "tour"
CLI = ROOT / "tools" / "aa_cmd.py"
sys.path.insert(0, str(ROOT / "tools"))


class TourError(RuntimeError):
    pass


def run(*args: str) -> dict:
    """跑一条 aa_cmd 子命令，返回它的一行 JSON；非零退出即失败。"""
    proc = subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        raise TourError("命令失败：%s\n%s" % (" ".join(args), proc.stderr.strip()[:800]))
    lines = [ln for ln in proc.stdout.splitlines() if ln.strip()]
    if not lines:
        raise TourError("命令无输出：%s" % (" ".join(args),))
    try:
        return json.loads(lines[-1])
    except json.JSONDecodeError as exc:
        raise TourError("输出不是 JSON：%s\n%s" % (" ".join(args), lines[-1][:300])) from exc


def p(name: str) -> str:
    return str(OUT / name)


# ---------------- 章节 ----------------

def ch01_quickstart(log: list) -> dict:
    """快速开始：新建、四堵墙、回读。"""
    dxf = p("01_quickstart.dxf")
    run("new", dxf)
    for wid, a, b in (
        ("W001", "0,0", "6000,0"),
        ("W002", "6000,0", "6000,4000"),
        ("W003", "6000,4000", "0,4000"),
        ("W004", "0,4000", "0,0"),
    ):
        log.append(run("wall", dxf, wid, "--p1", a, "--p2", b,
                       "--thick", "240", "--kind", "EXTERNAL"))
    log.append(run("show", dxf))
    return {"dxf": dxf}


def ch02_plan(log: list) -> dict:
    """平面构件：轴网 + 墙 + 门 + 窗 + 自动房间。"""
    dxf = p("02_plan.dxf")
    run("new", dxf)
    log.append(run("axis", dxf, "AX001", "--xcount", "2", "--xspace", "6000",
                   "--ycount", "2", "--yspace", "4000"))
    for wid, a, b in (
        ("W001", "0,0", "6000,0"),
        ("W002", "6000,0", "6000,4000"),
        ("W003", "6000,4000", "0,4000"),
        ("W004", "0,4000", "0,0"),
    ):
        log.append(run("wall", dxf, wid, "--p1", a, "--p2", b,
                       "--thick", "240", "--kind", "EXTERNAL", "--snap-axis"))
    log.append(run("opening", dxf, "D001", "--wall", "W001", "--kind", "DOOR",
                   "--width", "1000", "--pos", "1000"))
    log.append(run("opening", dxf, "C001", "--wall", "W003", "--kind", "WINDOW",
                   "--width", "1800", "--pos", "3000"))
    log.append(run("room", dxf, "--auto"))
    log.append(run("show", dxf))
    return {"dxf": dxf}


def ch03_vertical(log: list) -> dict:
    """竖向构件：电梯 + 坡道 + 阳台（M-VERT）。"""
    dxf = p("03_vertical.dxf")
    run("new", dxf)
    for wid, a, b in (
        ("W001", "0,0", "12000,0"),
        ("W002", "12000,0", "12000,8000"),
        ("W003", "12000,8000", "0,8000"),
        ("W004", "0,8000", "0,0"),
    ):
        log.append(run("wall", dxf, wid, "--p1", a, "--p2", b,
                       "--thick", "240", "--kind", "EXTERNAL"))
    # 电梯井：净空 2200×2200，中心 9600,1700
    for wid, a, b in (
        ("W101", "8380,480", "10820,480"),
        ("W102", "8380,2920", "10820,2920"),
        ("W103", "8380,480", "8380,2920"),
        ("W104", "10820,480", "10820,2920"),
    ):
        log.append(run("wall", dxf, wid, "--p1", a, "--p2", b,
                       "--thick", "240", "--kind", "INTERNAL"))
    log.append(run("elevator", dxf, "EL001", "--at", "9600,1700",
                   "--shaft", "2200x2200", "--car", "1600x1400",
                   "--door", "1100", "--door-side", "S", "--cw-side", "N",
                   "--shaft-walls", "W102,W104,W101,W103"))
    # 负数坐标必须写成 --p1=-4200,3000：argparse 会把 "-4200,3000" 误认成选项
    log.append(run("ramp", dxf, "RP001", "--p1=-4200,3000", "--p2=-120,3000",
                   "--width", "1500", "--slope", "12"))
    log.append(run("balcony", dxf, "BA001", "--wall", "W001", "--pos", "9000",
                   "--width", "3000", "--depth", "1200", "--rail", "100",
                   "--label", "阳台"))
    log.append(run("show", dxf))
    return {"dxf": dxf}


def ch04_dim(log: list) -> dict:
    """尺寸标注 M-DIM：定位链 + 墙厚 + 墙角坐标。"""
    dxf = p("04_dim.dxf")
    run("new", dxf)
    for wid, a, b in (
        ("W001", "0,0", "6000,0"),
        ("W002", "6000,0", "6000,4000"),
        ("W003", "6000,4000", "0,4000"),
        ("W004", "0,4000", "0,0"),
    ):
        log.append(run("wall", dxf, wid, "--p1", a, "--p2", b,
                       "--thick", "240", "--kind", "EXTERNAL"))
    log.append(run("wall", dxf, "W005", "--p1", "3000,0", "--p2", "3000,4000",
                   "--thick", "240", "--kind", "PARTITION"))
    log.append(run("opening", dxf, "D001", "--wall", "W001", "--kind", "DOOR",
                   "--width", "1000", "--pos", "1000"))
    log.append(run("opening", dxf, "C001", "--wall", "W002", "--kind", "WINDOW",
                   "--width", "1500", "--pos", "2400"))
    log.append(run("room", dxf, "--auto"))
    dims = run("dim", dxf, "--locate", "--thickness", "--coords")
    log.append(dims)
    log.append(run("audit", dxf))
    return {"dxf": dxf, "dims": dims}


def ch05_openings(log: list) -> dict:
    """高级门窗：组合门窗（带形窗）+ 转角窗。"""
    dxf = p("05_openings.dxf")
    run("new", dxf)
    for wid, a, b in (
        ("W001", "0,0", "6000,0"),
        ("W002", "6000,0", "6000,4000"),
        ("W003", "6000,4000", "0,4000"),
        ("W004", "0,4000", "0,0"),
    ):
        log.append(run("wall", dxf, wid, "--p1", a, "--p2", b,
                       "--thick", "240", "--kind", "EXTERNAL"))
    # 组合门窗 / 带形窗：kind=COMBO，面板序列合计必须等于洞口宽
    log.append(run("opening", dxf, "C001", "--wall", "W001", "--kind", "COMBO",
                   "--width", "3000", "--pos", "3000",
                   "--panels", "W1000;W1000;W1000"))
    # 转角窗：W001 与 W002 在 (6000,0) 共用角点
    log.append(run("corner-opening", dxf, "CW001",
                   "--wall-a", "W001", "--wall-b", "W002",
                   "--len-a", "1500", "--len-b", "1500",
                   "--height", "1500", "--sill", "900",
                   "--panels-a", "W750;W750", "--panels-b", "W750;W750"))
    log.append(run("show", dxf))
    return {"dxf": dxf}


def ch06_output(log: list) -> dict:
    """图框 + 附表 + 出图 + 质量审计（目标：audit 全绿）。

    图幅要按图大小选：18000×15000 @1:100 配 A3 刚合适；
    小图配大图幅会触发 sheet_underfill（提示换图幅，不是几何错误）。
    主要指标表没有独立 CLI 子命令，这里用 aa_lib 直连，顺便演示 Python 入口。
    """
    dxf = p("06_output.dxf")
    run("new", dxf)
    for wid, a, b in (
        ("W001", "0,0", "18000,0"),
        ("W002", "18000,0", "18000,15000"),
        ("W003", "18000,15000", "0,15000"),
        ("W004", "0,15000", "0,0"),
    ):
        log.append(run("wall", dxf, wid, "--p1", a, "--p2", b,
                       "--thick", "240", "--kind", "EXTERNAL"))
    log.append(run("wall", dxf, "W005", "--p1", "9000,0", "--p2", "9000,15000",
                   "--thick", "240", "--kind", "PARTITION"))
    log.append(run("opening", dxf, "D001", "--wall", "W001", "--kind", "DOOR",
                   "--width", "1500", "--pos", "3000"))
    log.append(run("opening", dxf, "C001", "--wall", "W003", "--kind", "WINDOW",
                   "--width", "2400", "--pos", "6000"))
    log.append(run("room", dxf, "--auto"))
    log.append(run("dim", dxf))
    log.append(run("sheet", dxf, "SH001", "--size", "A3",
                   "--project", "教程示例", "--drawing", "一层平面图", "--no", "建-01"))
    log.append(run("place", dxf))
    # 主要指标表：无独立 CLI 子命令，用库函数直连
    from aa_lib import Session, draw_table  # noqa: E402  (延迟导入，避免与 CLI 子进程混淆)
    draw_table(Session(dxf), (22000.0, 6000.0), "主要指标",
               ["项目", "数值"],
               [["层数", "1"], ["耐火等级", "二级"], ["结构形式", "框架"]],
               [3000.0, 3000.0])
    png = p("06_output.png")
    log.append(run("export", dxf, "--out", png, "--sheet", "SH001"))
    report = run("audit", dxf)
    log.append(report)
    return {"dxf": dxf, "png": png, "audit": report}


CHAPTERS = [
    ("01-quickstart", "快速开始", ch01_quickstart),
    ("02-plan", "平面构件", ch02_plan),
    ("03-vertical", "竖向构件", ch03_vertical),
    ("04-dim", "尺寸标注", ch04_dim),
    ("05-openings", "高级门窗", ch05_openings),
    ("06-output", "图框与出图", ch06_output),
]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="教程示例生成器")
    ap.add_argument("--list", action="store_true", help="只列章节")
    ap.add_argument("--out-dir", default=None,
                    help="产物目录（默认 samples/tour；测试用临时目录避免污染仓库）")
    args = ap.parse_args(argv)

    if args.list:
        for key, title, _fn in CHAPTERS:
            print("%-14s %s" % (key, title))
        return 0

    global OUT
    if args.out_dir:
        OUT = Path(args.out_dir).resolve()
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {}
    all_steps: list = []
    for key, title, fn in CHAPTERS:
        steps: list = []
        try:
            res = fn(steps)
        except TourError as exc:
            print("FAIL %s %s\n%s" % (key, title, exc))
            return 1
        summary[key] = {"title": title, **res}
        all_steps.extend({"chapter": key, **s} for s in steps)
        print("OK   %-14s %s" % (key, title))

    (OUT / "tour_report.json").write_text(
        json.dumps({"chapters": summary, "steps": all_steps},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print("产物目录：%s" % OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
