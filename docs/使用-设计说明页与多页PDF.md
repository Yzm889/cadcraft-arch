# 设计说明页、会签栏与多页 PDF

## 1. 设计说明页

`sheet` 命令新增三组参数，默认不影响原有图框：

```powershell
python tools\aa_cmd.py sheet out.dxf S005 --size A3 --scale 100 `
  --project "幼儿园教学楼" --drawing "设计说明" --no "建施-00" `
  --notes-file docs\设计说明示例.txt `
  --signature "建筑,严,2026-11-25" `
  --signature "结构,李,2026-11-25"
```

- `--note` 可重复，一行一段；`--notes-file` 读 UTF-8 文本，一行一段。
- 说明文字排在内框左上角：标题 7 mm、正文 4 mm、行距 6.5 mm；按估算字宽自动折行，超出可用高度直接报错，不静默截断。
- `--signature "专业,签名,日期"` 可重复，画在标题栏上方的会签栏，三列：专业 40 mm / 签名 45 mm / 日期 35 mm。
- 回读：`python tools\aa_cmd.py sheet out.dxf S005 --show S005`，属性 `AA_NOTES` / `AA_SIGN` 保存原文，`read_sheet_page()` 可读。

MCP 对应 `aa_sheet` 的 `notes`、`signatures` 数组；`aa_set_sheet` 改标题栏时会保留说明和签名。

## 2. 多页 PDF

先把每张图登记进图纸集，再按目录顺序合并：

```powershell
python tools\aa_cmd.py export-set out.dxf SS1 --outdir out\册子 `
  --fmt pdf --merge-pdf --pdf-out "out\册子\幼儿园教学楼.pdf"
```

- 页序严格等于 `sheet-set` 的登记顺序（也就是图纸目录顺序）。
- 缺一张图或某张 PDF 小于 256B 时整体报错，不会输出半本册子。
- 合并依赖 `pypdf`：`pip install pypdf`；未安装时给出明确提示，不静默退回逐张。
- MCP 对应 `aa_export_set` 的 `merge_pdf` / `pdf_out` 字段。

## 3. 打印线宽表

根目录 `plot_style.json` 可按图层覆盖 PNG 补粗的线宽：

```json
{"min_mm": 0.20, "layers": {"AA-WALL": 0.35, "AA-FRAME": 0.70}}
```

- `layers` 优先；没有命中时看 `colors`（图层颜色 ACI → 线宽）。
- 白线低于 `min_mm` 不补粗；非白层仍按图层颜色上色。
- 文件不存在时沿用 DXF 图层线宽；坏值（非数字、负数、>5 mm）直接报错。

## 4. 验收

- `python tests\test_pure.py`：纯几何、折行、线宽表、PDF 合并，不依赖 CADCraft。
- `python tests\test_sheet.py`：说明页文字/会签栏/属性回读，依赖 CADCraft。
- `python tests\test_sheetset.py`：逐张 PDF 与合并册页数，依赖 CADCraft；没有 pypdf 时打印跳过原因。
