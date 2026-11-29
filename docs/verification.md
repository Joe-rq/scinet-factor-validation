# MVP 上午 + 中午 — 验证记录（verification.md）

- 日期：2026-11-27
- 工作目录：`~/workspace/mvp-factor-synth/`（未用 /tmp；未创建任何 GitHub 仓库；未改动用户 GitHub 上的任何内容；未跑需要 Docker / API Key / GPU 的 AI-Scientist 真实运行）
- 依据：`~/workspace/feasibility/scinet-factor-validation-feasibility.md`（结论：有条件可行）

## 1. SciNet 筛选

命令：`curl` 下载 `data/tasks.csv` 与 `data/task_dimensions.csv`；`select_tasks.py`（Python 标准库，复算三分位）+ `select_tasks_final.py`（最终 9 个）。

- 下载结果：两个文件各 7,263 行（含表头）= 7,262 个任务，与可行性报告一致。
- 复算三分位：rl_index -0.538 / 0.481；elo_opus5 1299.3 / 1689.6，与报告给定值一致（断言通过）。
- 池子：field == Economics，subfield ∈ {Finance & Financial Economics, Econometrics}，physical_deployment == 0 → **52 个任务**（Finance & Financial Economics 27 个，Econometrics 25 个）。
- 严格分档结果：**高档 37 个候选；中档（rl 与 Elo 同时在中间三分位）只有 2 个；低档（rl < -0.538 且 elo < 1299.3）0 个。**
- 处理（已在 `data/selected_tasks.md` 中写明，未掩盖）：中档第 3 个取 OR-中档里离中心最近的 SNT02471（rl 0.549 略高于中档上限，Elo 1552.3 在中档内）；低档 3 个取池内 Elo 最低的 3 个（SNT02396 1126.8、SNT02452 1393.5、SNT02472 1402.6），明确标注为“池内相对低档”，不是真低档。
- 人工复核：9 个任务全部 physical_deployment == 0，均为案头/计算型；**没有一个需要受限数据、协调机构或实地工作，因此没有剔除任何任务，也没有补替补。** 复核发现的真正问题是映射质量参差（见 `data/selected_tasks.md` 最后一列）。
- 产出：`data/tasks.csv`、`data/task_dimensions.csv`、`data/selected_tasks.csv`、`data/selected_tasks.md`、`select_tasks.py`、`select_tasks_final.py`。

最终 9 个（档 / task_id / rl_index / elo_opus5 / elo_opus5_se）：

- high / SNT02459 / 1.941 / 3096.7 / 96.9
- high / SNT02412 / 1.706 / 2966.2 / 96.3
- high / SNT02467 / 2.045 / 2817.6 / 81.9
- mid / SNT02469 / 0.249 / 1372.5 / 118.9
- mid / SNT02475 / 0.359 / 1592.1 / 81.6
- mid / SNT02471 / 0.549 / 1552.3 / 95.2
- low (pool-relative) / SNT02396 / 0.436 / 1126.8 / 121.7
- low (pool-relative) / SNT02452 / -0.707 / 1393.5 / 89.6
- low (pool-relative) / SNT02472 / 1.665 / 1402.6 / 93.2

## 2. ai-factor-lab 基线 + 密封切分

命令：`git clone --depth 1 https://github.com/Joe-rq/ai-factor-lab.git ai-factor-lab`（本地克隆，未推送）；`python3 ai-factor-lab/examples/synthetic/run_demo.py`；改 `src/afm_core/synthetic.py` 后 `~/.local/bin/uv run pytest`。

- 克隆：成功，HEAD 为 `303e89c docs: dress up both README headers`。
- Demo 基线：退出码 0；prereg digest `e61fdc0f391a96c5e5fc7646762822185790bca032399bb7f964e735537bace0`；100 个候选；结局 recognized 3 / effective_negative 49 / no_value 47 / operational_error 1 / pending 0；阳性对照 `rank(f_29) -> no_value`（密封前全样本 Sharpe 0.2077）。与可行性报告一致。
- **时间异常（已记录，未掩盖）：** 本次 demo 实测墙钟约 31 秒（两次运行分别为 36.9 秒与 30.9 秒），而可行性报告为 0.994 秒；但 CPU 占用仅约 1–2 秒，单次 `simulate()` 实测约 0.005 秒。判断为本机当时的调度/节流所致，不是代码问题；脚手架评估本身每次运行不足 1 秒。
- 改动（仅一个文件）：`ai-factor-lab/src/afm_core/synthetic.py`，`git diff --stat` 为 +96 / -40 行。内容：`SyntheticResult` 增加 `split_day` / `observations_insample` / `observations_sealed` 三个可选字段；`simulate(expression, split_day=None)`，默认 `None` 时行为与原来完全一致；`split_day=600` 时按仓位日切分（<600 为 in-sample，>=600 为密封），顶层指标键为密封值，另附 `*_insample` / `*_sealed` 键与 `combined_score`（= 密封 Sharpe）。切分无前视（rank 窗口只看过去）；阴性对照字段在建世界时对全样本收益做了正交化，这只会让它更难被误认，不会让它更容易被误认。
- 切分自检（全部通过）：
  - 无切分调用与改动前逐值相同：`rank(f_00)` Sharpe 3.748382202609012，fitness 3.3694158911697505，turnover 0.39004976197198926，observations 940。
  - `split_day=600`：observations_insample 541，observations_sealed 399；`rank(f_00)` 密封 Sharpe 3.9491635511125653（in-sample 3.5988），`f_00` 密封 Sharpe 4.2206；`rank(f_29)` 密封 Sharpe 1.4627（in-sample -0.7563）；`rank(f_28)` 密封 Sharpe None；`combined_score` == 密封 Sharpe；`split_day=10` 正确报 ValueError。
  - `~/.local/bin/uv run pytest`：**34 passed in 1.71s**；`scripts/check-structure.py`：structure check passed。**没有改任何测试**，向后兼容成立。注意：本机 `uv` 不在默认 PATH 里，须用完整路径 `~/.local/bin/uv`。

## 3. 手写脚手架

目录：`tasks/factor_synth/`，文件：`task.md`、`evaluate.py`、`prereg.md`、`program_0/program_spec.toml`、`program_0/src/program.py`、`requirements.txt`（零运行时依赖）。

- 预注册摘要（用 `afm_core.prereg` 真实算出，非手填）：`4654138397c5814a288ecf2c376046c0c604d67aaaf17e544414303ad00c24ef`；`evaluate.py` 每次运行都重算并比对，不一致即退出码 2。4 个门禁均为密封期指标：sharpe_floor >= 2.0、fitness_floor >= 2.0、turnover_cap <= 0.80、direction mean_pnl > 0。
- `evaluate.py` 流程：验预注册摘要 → 先跑阳性对照（`rank(f_29)` 须为 no_value，`rank(f_28)` 须为 operational_error；任一失败则整次评估判 operational_error，退出码 2）→ 模拟候选表达式（split_day=600）→ 密封门禁打分 → 写 `metrics.json` / `correct.json`。`correct` 仅当 verdict==pass。

## 4. 三个对照（直接跑 evaluate.py，未用 AI-Scientist）

| # | 输入 | 密封 Sharpe | 密封 fitness | 密封 turnover | 预期结局 | 实际结局 | correct | 退出码 |
|---|---|---|---|---|---|---|---|---|
| 1 | 基线 `rank(f_00)`（program_0） | 3.9492 | 3.6986 | 0.3818 | recognized | recognized | true | 0 |
| 2 | 阴性对照 `rank(f_29)` | 1.4627 | 0.6680 | 0.5807 | no_value | no_value | false | 0 |
| 3 | 零方差 `rank(f_28)` | None | None | 0.0 | operational_error | operational_error | false | 0 |

三次运行的内部阳性对照全部通过（controls_ok True），且三次 `metrics.json` 里的 prereg_digest 均与冻结值一致。证据在 `tasks/factor_synth/runs/{baseline,negative_control,zero_variance}/{metrics.json,correct.json}`。

**诚实注记：** 阴性对照 `rank(f_29)` 的密封 Sharpe 是 1.4627，不是接近 0；in-sample 是 -0.7563。400 天密封期的噪声带很宽（t 值约 1.84），是它现在判 no_value，全靠 sharpe_floor 2.0 这道门禁兜住。如果将来有人把门禁放宽到 1.5 以下，这个对照会翻成 recognized——密封期短是本 MVP 的真实局限，不是脚手架的 bug，但必须记下来。

## 未做的事（明确写出）

- 未创建任何 GitHub 仓库；本地克隆未推送（`git status` 仅显示 `src/afm_core/synthetic.py` 一个文件被修改）。
- 未跑 AI-Scientist 真实运行：无 Docker、无 API Key、无 GPU 的本机限制未变；`agsci doctor` / `--dry-run` / 最小真实运行属于下午部分，不在本次范围内。
- 未补交易成本、回撤、IC；合成世界仍是单植入信号、单 regime。
