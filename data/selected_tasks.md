# SciNet 任务筛选 — MVP 上午

- 日期：2026-11-27
- 来源：https://raw.githubusercontent.com/lukasalthoff/scinet/main/data/tasks.csv（7,263 行含表头 = 7,262 个任务）、`data/task_dimensions.csv`（同为 7,263 行），本地副本在 `data/`。SciNet LICENSE 文件为 CC BY 4.0，需署名。
- 筛选脚本：`select_tasks.py`（三分位复算）+ `select_tasks_final.py`（最终 9 个），均用 Python 标准库。
- 全库三分位（实测复算，与可行性报告一致）：rl_index -0.538 / 0.481；elo_opus5 1299.3 / 1689.6。
- 池子：field == Economics，subfield ∈ {Finance & Financial Economics, Econometrics}，physical_deployment == 0 → **52 个任务**（Finance & Financial Economics 27 个，Econometrics 25 个）。

## 限定（必须先读）

1. **SciNet 里没有现成的“量化因子挖掘”任务。** 这 9 个是通用研究任务，映射到因子表达式是人工工作，不是自动的；映射质量见下表最后一列。
2. **Elo 不是成功率。** Elo 是 Haiku 5.5 对 Opus 5 的成对比较经 Bradley–Terry 得到的相对排名，从未用 Opus 5 实际跑任务检验过；中位标准误约 106 分，相邻任务排序不可靠。本项目的核心假设（Elo 能预测真实成功率）就是待验证的，不能当前提。
3. **低档是相对低档，不是真低档。** 按严格规则（rl_index < -0.538 且 elo_opus5 < 1299.3），52 个任务的池子里**一个低档任务都没有**；严格中档（rl 与 Elo 同时落在中间三分位）也**只有 2 个**。因为经济学/金融任务在 SciNet 里整体偏高，池子本身就是偏的。下表把这一点写在 tier_rule 里，没有假装三档都是严格三分位。

## 最终 9 个任务

| 档 | task_id | 任务原文 | subfield | rl_index | elo_opus5 | elo_opus5_se | 档位规则 | 到因子表达式的映射 |
|---|---|---|---|---|---|---|---|---|
| high | SNT02459 | Characterize the distributional and temporal properties of return series using descriptive statistics and normality tests. | Finance & Financial Economics | 1.941 | 3096.7 | 96.9 | 严格：rl>0.481 且 elo>1689.6 | 直接：描述收益序列分布/正态性——映射为候选因子的密封期收益诊断。 |
| high | SNT02412 | Test model assumptions, such as functional form or distributional form, using formal specification tests. | Econometrics | 1.706 | 2966.2 | 96.3 | 严格：rl>0.481 且 elo>1689.6 | 直接：形式化设定检验——映射为候选因子的门禁检查。 |
| high | SNT02467 | Derive standardized quantitative measures from observed data by fitting or applying established formulas. | Finance & Financial Economics | 2.045 | 2817.6 | 81.9 | 严格：rl>0.481 且 elo>1689.6 | 直接：用既定公式从数据导出标准化定量指标——映射为计算候选因子的密封期指标。 |
| mid | SNT02469 | Draw on behavioral finance concepts such as investor sentiment and cognitive biases when explaining market anomalies. | Finance & Financial Economics | 0.249 | 1372.5 | 118.9 | 严格中档（rl 与 Elo 同在中间三分位） | 松散/概念型：情绪与认知偏差数据不在合成世界里，无法写成因子表达式，仅作为 SciNet 侧待检验的预测保留。 |
| mid | SNT02475 | Incorporate agency theory and corporate governance frameworks when examining firm financial decisions. | Finance & Financial Economics | 0.359 | 1592.1 | 81.6 | 严格中档（rl 与 Elo 同在中间三分位） | 松散/概念型：公司治理数据不在合成世界里，仅作为 SciNet 侧待检验的预测保留。 |
| mid | SNT02471 | Evaluate the external validity of results across developed and emerging financial markets. | Finance & Financial Economics | 0.549 | 1552.3 | 95.2 | 近中心 OR-中档：rl 0.549 略高于中档上限，Elo 在中档内；严格中档只有 2 个任务 | 部分：跨发达/新兴市场的外推有效性；合成世界是单一 regime，跨市场无法检验，仅作为 SciNet 侧待检验的预测保留。 |
| low (pool-relative) | SNT02396 | Construct new hypothesis test statistics and testing procedures to detect misspecification or parameter instability. | Econometrics | 0.436 | 1126.8 | 121.7 | 池内相对低档：池内 Elo 最低（1126.8）；严格低档在池内为空 | 直接：构造新的假设检验统计量——映射为候选因子的诊断检查。 |
| low (pool-relative) | SNT02452 | Address endogeneity in corporate finance research using instrumental variables or natural experiments. | Finance & Financial Economics | -0.707 | 1393.5 | 89.6 | 池内相对低档：池内 Elo 第 3 低，rl 单独看属低档；严格低档在池内为空 | 部分：工具变量/自然实验处理内生性；工具变量不在合成世界里，只能作为识别设计任务，不能写成因子表达式。 |
| low (pool-relative) | SNT02472 | Evaluate the realized economic performance of trading or hedging strategies, accounting for implementation frictions. | Finance & Financial Economics | 1.665 | 1402.6 | 93.2 | 池内相对低档：池内 Elo 第 4 低；严格低档在池内为空 | 直接，且是池内与因子最相关的任务：评估交易/对冲策略已实现经济表现并计入执行摩擦——但合成世界零成本，“摩擦”部分在补成本之前无法检验（已知缺口）。 |

## 人工复核

9 个任务全部 physical_deployment == 0，均为案头/计算型任务；**没有一个需要受限数据、协调机构或实地工作，因此没有剔除任何任务，也没有补替补。** 复核发现的真正问题不是“不能做的任务”，而是映射质量参差：高档 3 个和 SNT02396、SNT02472 可直接映射；SNT02469、SNT02475、SNT02471、SNT02452 只能部分或松散映射——这 4 个在扩到 12–20 个任务之前必须先修映射，否则验证会变成“自己出题自己答”。

机器可读表：`data/selected_tasks.csv`（与本表同内容，含 tier_rule 与 factor_mapping 两列）。
