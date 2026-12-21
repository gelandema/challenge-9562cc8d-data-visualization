# SYNTHETIC 示例输出（非正式案例）

本目录是 `synthetic/viz_spec.json` 的真实文本产物，仅用于展示输入、图、源行、图注、图元素映射和独立核验结果之间的对应关系。它**不是** UCI Concrete / Iris / Wine 或任何正式案例的答案。

- 输入：`viz_spec.json`、`input/00_main.csv`
- 图中文本：`figures/figure_01_calibration_scatter.svg`
- 逐元素依据：`figure_map.json`、`data/figure_01_calibration_scatter.csv`
- 说明与核验：`caption.md`、`run.json`、`verification.json`、`result.json`
- 复跑入口：`reproduce.py`，默认写到新的 `reproduced/` 目录

复现命令：

```bash
python resources/visualize.py --spec synthetic/viz_spec.json --output-dir ./synthetic-output
python resources/verify_visualization.py --output-dir ./synthetic-output
```

为遵守纯文本提交约束，本目录省略了本次运行同时生成的 PDF 和 PNG 二进制文件；SVG 保留为真实矢量文本。`result.json` 中仍保留原来的 PDF/PNG 路径，按上面命令重新生成即可得到完整三格式输出。`verification.json` 记录的是完整运行时的独立复算结果，0 error。
