# 工程消融：v1.0.0 → v1.1.0

本目录是**本作品已发布 v1.0.0 代码**与**当前 v1.1.0 Skill**在同一 synthetic 输入上的可复跑工程对照，不是平台基础 Agent 对照，也不对应任何官方分数或官方增益。基线代码固定在 `baseline_v1_0/resources/`，不依赖 Git 历史即可复跑。

```bash
python benchmark/run_ablation.py
```

实测报告：`benchmark/results/ablation_v1_0_vs_v1_1.json`。运行环境为 Python 3.12.14 / Windows；所有输入为 12 行合成表，不含 UCI 正式快照。

| 探针 | v1.0.0 | v1.1.0 | 直接观察 |
|---|---|---|---|
| 75 mm 双分面散点（仅窄面板提示） | `partial`，退出 1 | `partial`，退出 1，核验 0 error | 保守策略：窄面板警告仍为 blocking，不降级 |
| 分类频数柱 `statistic=count` | `failed`，退出 2 | `passed`，退出 0，核验 0 error | 新增真实类别频数能力 |
| 散点 OLS 趋势 `trend={"method":"ols"}` | `failed`，退出 2 | `passed`，退出 0，核验 0 error | 新增趋势并接受独立数值复算 |
| 完整工作流（inspect→出图→核验→finalize） | 4 次子进程调用，契约完整 | 2 次子进程调用，契约完整 | 调用次数减少 2 次 |

对照口径与限制：

- 基线是 v1.0.0 的同一套绘图/核验/Adapter 代码，不是手写的弱化绘图脚本；新旧两边都输出真实 SVG/PDF/PNG，核验器均为独立实现。
- 三个图件探针只比较对应能力是否得到可核验的 `passed`；工作流探针两边均运行完整四步含义后再比较调用次数，且 `contract_complete=true`。
- 这不是使用真实 Agent 的随机试验，不能外推为官方“使用增益”分数；它的作用是让每次改动的前后差异可由第三方复跑核对。
