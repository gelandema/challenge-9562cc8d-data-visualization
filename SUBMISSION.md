# SUBMISSION — 可核验科研图件

## 好任务

科研图常见的严重问题并非“不够漂亮”，而是图的一条误差线、一根柱或一个相关色格无法回到原值：静默去重改变 n，缺失补零改变均值，SD/SEM 混写改变不确定性，类别过多和缺字使正式报告不可读，PNG/SVG 仅有正确扩展名并不代表可投稿。Harbor 固定 Concrete/Iris/Wine/SQLite 案例需要一条同时处理表格、查询、统计、视觉编码、导出和复算的最小工作流。

本作品聚焦“声明式出图 + 独立逐元素核验”。它给出实际图、每图源行和可编辑代码；对不能支持的科学含义选择拒绝或 partial，而不是猜测。正式数据不随作品附带，也不下载，synthetic 示例只证明接口和测试，不冒充固定案例答案。

## 好作品

Agent 入口为 `SKILL.md`，正常路径只需两条命令：`run_workflow.py inspect` 读取实际 case/task/output_contract；写完 `viz_spec.json` 后，`run_workflow.py run` 在一次调用内完成冻结输入、绘图、独立核验与动态契约 finalize。未解析语义字段会明确返回 partial，Agent 补写真实值后再运行 `finalize`。底层 `visualize.py`、`verify_visualization.py`、`harbor_case.py` 仍可单独审查。

绘图器支持 scatter、真实日期/序列 line、histogram、box、violin、grouped bar、correlation heatmap，以及 group、facet、面板编号、单位、样本量、显著性和条件式 scale bar。v1.1.0 新增分类频数柱 `statistic=count`（不需要 y，不得附误差或显著性，可按组交叉计数）和散点 OLS 趋势线（按组拟合，记录斜率、截距、R²、p、95% 系数区间、n、源行和 SVG 端点）。bar 明确 mean/raw/count 与 none/SD/SEM/双侧95%t CI，支持 Welch t、Mann–Whitney 和 Holm。Okabe-Ito 色板与 marker/线型共同编码。

警示分为 `advisory` 与 `blocking`：窄面板、色板复用、小样本保留在 `warnings/uncertainty`，不把完整结果误标为 partial；缺字/溢出、不可估计误差或趋势、越界 bin 等仍为 blocking 并返回非零。输入只读；SQLite 同时有只读 URI、query_only 和 authorizer。缺失/重复必须声明，类别过多、非正 log、无物理含义 scale bar、不规范 line、未实现双轴会拒绝。

产物包括真 SVG/PDF、至少300dpi PNG、逐图 CSV、元素级 figure_map、caption、冻结 spec/input、源码、reproduce、run/result。核验器不依赖绘图器结论，直接重读冻结输入，复算数值与实际 SVG 点/线/矩形/误差线/趋势线/色格，核对样本量、统计口径、图注和 hash，并读取 PDF/PNG 物理属性和嵌字体。篡改图片、map 或图注会失败。`examples/synthetic_public_interface/` 提供一个明确标为 SYNTHETIC 的纯文本示例输出。

## 好效果

本地完整 synthetic 套件为 32 项 unittest（含 SD/SEM/CI、拒绝与篡改子情形），最终运行 32/32 通过。既有 27 项回归覆盖精确散点与 SVG 坐标、折线、直方图 bin、box/violin、三种误差语义、raw 柱、显著性、相关/n/实际 RGB、log、类别上限、缺失/重复、字体/中文、PNG DPI/像素/mm、PDF/SVG 签名与字体、SQLite 读写边界、PNG/map/CSV/caption/vector 篡改、Harbor 字段 partial 行为以及 reproduce 字节一致；新增 5 项覆盖频数柱精确计数与禁止混用、OLS 独立复算与 map 篡改、advisory 不降级、两命令工作流。

可复跑工程消融见 `benchmark/run_ablation.py` 与 `benchmark/results/ablation_v1_0_vs_v1_1.json`：在相同 12 行 synthetic 输入上，公开 v1.0.0 与当前 v1.1.0 的前后对照为——仅窄面板提示的分面图从 `partial`（退出1）变为 `passed`（退出0，核验0 error）；频数柱和 OLS 两个能力探针从退出2变为通过并由独立核验确认（2/2）；完整 inspect→出图→核验→finalize 工作流从 4 次子进程调用降为 2 次，两边契约均完整。该探针属于本作品代码自身消融，不是平台基础 Agent 对照，不声称官方分数或官方增益。

已知边界：双轴不在该最小成果实现，显著性仅 grouped bar，相关分组须拆图；hash 链不是可信数字签名；最终投稿仍需按期刊规范目检。公开作品地址见 `GITHUB_URL.txt`：<https://github.com/gelandema/challenge-9562cc8d-data-visualization>。
