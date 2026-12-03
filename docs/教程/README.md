# cadcraft-arch 教程

> 目标：让你在 30 分钟内从"没装过"到"画出一张带图框、能出 PNG 的平面图"。
> 每一章的命令都来自 `tools/tour.py`，并且每次提交前都会被 `tests/test_tour.py` 重跑一遍——
> **本教程里的命令是能跑的，输出数字是真实的**，不是手写的。

---

## 0. 这套教程怎么用

三种读法，按你的目的选：

| 你想做的事 | 读法 |
|---|---|
| 先看看这软件能画成什么样 | 直接看 [06-图框与出图](06-图框与出图.md) 末尾的 PNG 与 audit 读数 |
| 马上开始画图 | 按 01 → 02 顺序读，每章 5 分钟 |
| 查某个命令怎么用 | 看 [README 的"用法"章节](../../README.md#用法)，本教程只讲主线 |

**先跑一遍再读**（推荐）：

```powershell
cd C:\Users\19891\Desktop\CADcraf\cadcraft-arch
python tools\tour.py
```

它会生成 `samples/tour/` 下的 6 张示例图和 1 张 PNG，并写一份
`samples/tour/tour_report.json`（每一步 CLI 的原始回读结果）。你可以对着产物读教程。

---

## 1. 环境要求

| 项 | 要求 | 怎么确认 |
|---|---|---|
| Python | 3.11+ | `python --version` |
| CADCraft | 0.20.1（`cadcraft-cli`） | `cadcraft-cli --version` |
| 依赖 | **无第三方包**（标准库即可） | 不需要 `pip install` |
| 可选 | Pillow（PNG 补线宽像素断言）、pypdf（多页 PDF 合并） | 缺了不影响画图，只影响对应高级功能 |

CLI 路径默认找 `C:\Users\19891\AppData\Local\Programs\ArtCraft\CADCraft\cadcraft-cli.exe`；
装在别处就设环境变量：

```powershell
$env:CADCRAFT_CLI = "D:\YourPath\cadcraft-cli.exe"
```

---

## 2. 章节

| 章 | 内容 | 产物 | 关键数字 |
|---|---|---|---|
| [01 快速开始](01-快速开始.md) | `new` / `wall` / `show` | `01_quickstart.dxf` | 4 堵墙 |
| [02 平面构件](02-平面构件.md) | 轴网 / 门窗 / 房间 / 自动搜环 | `02_plan.dxf` | 1 轴网 + 4 墙 + 2 洞口 + 1 房间 |
| [03 竖向构件](03-竖向构件.md) | 电梯 / 坡道 / 阳台（M-VERT） | `03_vertical.dxf` | 8 墙 + 电梯 + 坡道 + 阳台 |
| [04 尺寸标注](04-尺寸标注.md) | 定位链 / 墙厚 / 墙角坐标（M-DIM） | `04_dim.dxf` | 20 条尺寸，其中定位 6 / 墙厚 4 / 坐标 4 |
| [05 高级门窗](05-高级门窗.md) | 组合门窗 / 转角窗（M-OPEN） | `05_openings.dxf` | 组合窗 + 转角窗 |
| [06 图框与出图](06-图框与出图.md) | 图框 / 自动排附表 / PNG / audit | `06_output.dxf` + `.png` | audit `count=0 / errors=0`，`corner_gap=0` |

---

## 3. 三条贯穿全教程的约定

### 3.1 每条命令都返回一行 JSON，且是"回读校验后"的结果

不是"命令已发送"，而是"画完了、读回来了、核对过了"。失败返回
`{"ok": false, "error": "..."}` 且**图纸零残留**（整图字节回滚）。

### 3.2 每个构件 = 一个块 + 一组 `AA_` 属性

例如 `AA_WALL_W001`、`AA_ELEVATOR_EL001`、`AA_OPENING_D001`。
所有关键尺寸都能用 `show` 或 `--show` 回读，不靠"看图猜"。

### 3.3 负数坐标要写成 `--p1=-4200,3000`

`argparse` 会把 `-4200,3000` 误认成选项。凡是坐标以 `-` 开头，都用 `=` 连接：

```powershell
python tools\aa_cmd.py ramp a.dxf RP001 --p1=-4200,3000 --p2=-120,3000   # 对
python tools\aa_cmd.py ramp a.dxf RP001 --p1 -4200,3000 --p2 -120,3000   # 错：expected one argument
```

---

## 4. 学完之后

- 想看完整命令表：`python tools/aa_cmd.py --help`
- 想让 AI 直接调用：看 README 的「MCP 工具」章节，`python tools/aa_mcp.py --selftest`
- 想改实现：先读 [构件数据存储规格](../构件数据存储规格.md)，再读 `tests/test_*.py` 的断言
- 想知道还差什么：`ROADMAP.md` 的 M3 清单

