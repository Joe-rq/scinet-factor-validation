# 任务清单 v2 设计修正 — 为什么“低档”是空的，以及怎么修

- 日期：2026-11-27（晚上）
- 针对：`~/workspace/mvp-factor-synth/` 里已通过的 MVP 上午 + 中午部分
- 结论：**脚手架没问题，验证设计有问题。** 在建仓库、烧 Docker / API 预算之前，先修设计，否则扩到 12–20 个任务也测不出 Elo 到底能不能预测成功。

## 1. 发现：低 Elo 不是“计算难”，而是“要找人、要数据”

MVP 报告里写了：52 个候选任务里严格低档（rl_index < -0.538 且 Elo < 1299.3）一个都没有，所以低档 3 个只能取“池内相对最低”。我今晚用同一份 SciNet 数据复算了一下，这不是抽样运气，是结构性的。

全库 7,262 个任务里，严格低档且 physical_deployment = 0 的有 297 个。按类别分：

- Data Analysis：120 个
- Data Gathering：106 个
- Ideation & Hypothesis Generation：30 个
- Reading & Knowledge Acquisition：27 个
- Theoretical Analysis：11 个

只看量化相关的 4 个领域（Economics、Statistics、Mathematics、Business & Management），严格低档有 37 个，排 Elo 最低的前 25 个里，绝大多数是同一类话：

- SNT02523（Elo 434）：“Coordinate with antitrust agencies … to access confidential firm-level data.”
- SNT01464（Elo 537）：“Coordinate with multinational enterprises to gain access to proprietary data…”
- SNT02570（Elo 693）：“Negotiate data use agreements with government agencies to access restricted labor market microdata.”
- SNT02647（Elo 744）、SNT01524（Elo 754）、SNT01424（Elo 811）……全是 negotiate / coordinate / acquire / partner with … to access data。

剩下少数几个不是协调类，而是纯数学证明题，例如 SNT04833（Elo 786，Number Theory）、SNT04813（Elo 820，Geometry & Topology），同样写不成因子表达式。

**大白话：** SciNet 里 Elo 低的任务，低的原因主要是“这活得靠人去谈、去拿受限数据、去协调机构”，不是“这道计算题很难”。而我们的 factor_synth 脚手架只能跑计算类任务 —— 恰好就是 Elo 高的那类。所以“高 Elo 跑得好、低 Elo 跑得差”这个比较，从一开始就没法公平地做：低档任务要么根本进不了脚手架，要么进来了就不是真低档。

## 2. 后果：现在这 9 个任务测不出假设

- 高档 3 个（SNT02459 / 02412 / 02467）全是 Data Analysis，映射直接，没问题。
- 中档里 SNT02469、SNT02475 是 Ideation 类（行为金融、代理理论），合成世界里根本没有情绪、公司治理这些数据，只能当“预测”留着，不能当“可跑任务”。
- 低档 3 个是池内相对最低，其中 SNT02452（Elo 1393.5）本身 rl_index 是 -0.707（确实低），但任务是“用工具变量 / 自然实验处理内生性”，合成世界里没有工具变量；SNT02472（Elo 1402.6）的 rl_index 反而是 1.665（很高），Elo 和 rl_index 在这里是**打架**的。

两个预测指标本身也不一致：SNT02472 rl 1.665 但 Elo 只有 1402.6；SNT02639（见下）rl 0.76 但 Elo 只有 968。MVP 用的是“rl 和 Elo 同时满足才算一档”，这两个指标分歧大的任务会被硬塞进某一档。

所以：**扩到 12–20 个任务不会修好这个问题**，只会把同一个混淆放大。下午的 Docker 真实运行如果按现在这 9 个任务跑，花的是 API 钱，测的却是一个被混淆掉的比较。

## 3. 修正方案（推荐）：收窄验证范围 + 把“能不能跑”本身当成一个检验

### 推荐方案 A — 只在 Data Analysis 类任务里做连续预测

1. 把验证范围收窄到 **category = Data Analysis、physical_deployment = 0** 的任务，并在预注册里写明排除规则：协调类、拿受限数据类、实地工作类任务不在本次验证范围内（不是“失败”，是“不适用”）。
2. 不再用高/中/低三档分组比较，改用 **Elo 做连续预测变量**：在 Data Analysis 任务里，Elo 越高，密封 Sharpe 是否系统性越高。用相关性 / 回归回答，而不是三组均值回答。
3. 另加一个**二元检验**：Elo 能不能预测一个任务“能不能被写成 factor_synth 脚手架”。低 Elo 的协调类任务在这里不是被丢掉的数据，而是检验的正样本 —— 预测“不可跑”，实际也不可跑，就是预测对了。

这样改的好处：低档问题消失了（不再需要一个“真低档”），协调类任务从“麻烦”变成了“证据”，而且结论的适用范围是诚实的：只针对可计算的 Data Analysis 任务，不假装覆盖全部科研任务。

### 备选方案 B — 换任务家族

如果非要保留“低档也能跑”的三档设计，那就得离开因子挖掘，换一个低 Elo 仍然是计算难度的任务家族（例如纯数学证明类）。代价是 factor_synth 脚手架作废，整个 MVP 要重做。不推荐。

## 4. 如果走方案 A，低档可以换成谁

只在 Data Analysis、physical_deployment = 0、量化相关 4 个领域里，按 Elo 从低往高排，最靠前的几个候选（供人工复核，不是定稿）：

| task_id | Elo | rl_index | 领域 / 子领域 | 任务（原文） | 备注 |
|---|---|---|---|---|---|
| SNT02639 | 968 | 0.76 | Economics / Public Economics | Decompose incidence of taxes and transfers across income groups using microsimulation or structural models. | 微观模拟，计算类；但 Elo 低、rl 高，两指标分歧大，正好能检验“到底哪个指标更准” |
| SNT02425 | 983 | 0.22 | Economics / Economic History | Devise computational or counterfactual procedures to produce estimates that standard calculation cannot deliver. | 计算 / 反事实程序，映射直接，是低档里最像“可跑任务”的一个 |
| SNT02558 | 1077 | 0.63 | Economics / Labor Economics | Construct non-wage outcome measures, such as job match quality or absence, from survey and administrative data. | 构造度量，计算类；需要调查/行政数据，合成世界里要先定义替代数据 |
| SNT02643 | 1103 | 0.01 | Economics / Public Economics | Estimate behavioral elasticities of taxable income, labor supply, or consumption in response to tax rate changes. | 估计弹性，计算类；rl 接近 0，Elo 低，适合当“低 Elo 但可计算”的对照 |

注意：即使是这几个，里面也有“外部有效性 / 泛化判断”类的任务（例如 SNT02518 Elo 978、SNT02420 Elo 1094），那类判断在单 regime 合成世界里测不了。所以 v2 清单仍需人工逐条定映射，不能只按数字筛。

## 5. 建议的下一步顺序

1. 先拍板方案 A（收窄范围 + 连续预测 + 二元检验），把这条写进预注册，再动代码。
2. 再按方案 A 重筛一次任务清单（Data Analysis 类内按 Elo 连续取样，不再硬凑三档），替换掉 4 个只能松散映射的任务（SNT02469、SNT02475、SNT02471、SNT02452）。
3. 然后才是建仓库、下午 Docker 真实运行。顺序反过来，跑出来的结果解释不清。

## 证据来源

- 数据：`~/workspace/mvp-factor-synth/data/tasks.csv`、`task_dimensions.csv`（SciNet，7,262 个任务，2026-11-27 下载）
- 切点：rl_index 三分位 -0.538 / 0.481；elo_opus5 三分位 1299.3 / 1689.6（与可行性报告一致）
- MVP 报告：`~/workspace/mvp-factor-synth/verdict.md`、`data/selected_tasks.csv`
- 上述 297 / 37 / 416 等数字均为今晚用 Python 标准库对同一份 CSV 的复算结果，不是引用二手数字。
