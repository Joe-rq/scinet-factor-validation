# scinet-factor-validation 可行性验证报告

- 验证日期：2026-11-27（UTC）
- 验证人：子代理（只读验证，未创建任何 GitHub 仓库，未改动用户 GitHub 上的任何内容）
- 项目设想：用 SciNet 选任务、预测 AI 可行性，用 AI-Scientist-v3 的编排跑实验，用 Joe-rq 的 ai-factor-lab 做审计兜底；先只做合成数据，不碰真实平台数据。
- 结论：**有条件可行**

## 0. 本机测试环境（实测）

- OS：Linux htch-runtime 7.0.0-44-generic x86_64
- Python：3.12.3（系统自带）；git 2.43.0、curl、jq、node v24.22.1、codex-cli 0.164.0-alpha.9 均已安装
- 初始状态：**uv 未安装、Docker 未安装、nvidia-smi 未安装、本机环境变量中无任何 API Key**
- 验证中安装了 uv 0.13.10（`~/.local/bin/uv`，官方安装脚本，约 4 秒完成）
- 磁盘：`/tmp` 是 512 MB tmpfs，验证结束时已 100% 占满（仅剩 680 KB）；`/home/hatch` 有 149 GB 空余。**测试放在 `/tmp/feasibility/` 下，这是下面 scipy 安装失败的直接原因，见 §2。**
- 测试目录（临时，/tmp 可能被清理）：`/tmp/feasibility/ai-factor-lab`、`/tmp/feasibility/ai-scientist-v3`、`/tmp/feasibility/scinet-data`

## 1. SciNet 数据：通过，可公开下载，可按任务筛三档

来源：
- https://github.com/lukasalthoff/scinet （README，v1.11.0）
- https://github.com/lukasalthoff/scinet/blob/main/TASK_DIMENSIONS.md
- 原始 CSV：https://raw.githubusercontent.com/lukasalthoff/scinet/main/data/tasks.csv 等

### 1.1 公开与下载（实测）

- 仓库公开，数据全部是 UTF-8 CSV，见 SciNet README “Data files”：“All files are UTF-8, comma-separated CSV”。
- 实测用 `curl` 下载成功：
  - `data/tasks.csv`：1.5 MB，7,263 行（含表头）= **7,262 个任务**，与 README 一致
  - `data/task_dimensions.csv`：2.4 MB，7,263 行（含表头）= 7,262 行
  - `data/task_time.csv`：3.5 MB，18,284 行（含表头）
  - `data/rl_index_subfields.csv`：52 KB，319 行（含表头）= **318 个子领域**，与 README 一致
- 层级（实测 `tasks.csv` 统计）：6 个 domain、34 个 field、318 个 subfield；level 分布 subfield 6,777 / field 321 / domain 134 / universal 30；category 以 Data Analysis 3,115、Data Gathering 2,966 为主。

### 1.2 有没有量化 / 金融 / 经济学

**没有名为“量化因子挖掘”的任务，也没有“Quantitative Finance”这个 field。这是本验证最重要的发现之一。**

最接近的（实测 `tasks.csv` 统计）：

| 层级 | 名称 | 任务数（实测） |
|---|---|---|
| field | Economics（经济学） | 348 |
| field | Business & Management（商业与管理） | 202 |
| field | Statistics（统计学） | 123 |
| field | Mathematics（数学） | 156 |
| subfield | Finance & Financial Economics（金融与金融经济学，属 Economics） | 28 |
| subfield | Econometrics（计量经济学，属 Economics） | 25 |
| subfield | Finance & Accounting（金融与会计，属 Business & Management） | 18 |

关键词粗筛（会误伤，仅作参考）：
- `Finance` 51 个任务、`Financial` 46 个、`Econometric` 30 个、`Portfolio` 5 个、`Investment` 6 个、`Trading` 仅 2 个
- `factor` 102 个命中，但大多是其他学科里的英文单词 factor（如 Cancer Biology、Climate Science），**不能直接当因子任务用**，必须人工映射。

Economics 的 348 个任务中，Data Analysis 212 个、Data Gathering 80 个、Ideation 38 个——说明 SciNet 能提供的是“研究任务”，不是“因子表达式”。从 SciNet 任务到因子挖掘脚手架的映射是**人工工作**，不是自动的。

可直接用作候选的例子（实测，按 Elo 降序）：
- `SNT02459` Finance & Financial Economics，Elo 3096.7（全库最高），rl_index 1.941，physical_deployment 0.0：“Characterize the distributional and temporal properties of return series using descriptive statistics and normality tests”
- `SNT02467` Finance & Financial Economics，Elo 2817.6，rl_index 2.045：“Derive standardized quantitative measures from observed data by fitting or applying established formulas”
- `SNT02412` Econometrics，Elo 2966.2，rl_index 1.706：“Test model assumptions, such as functional form or distributional form, using formal specification tests”
- `SNT02401` Econometrics，Elo 2780.0，rl_index 1.875：“Diagnose and correct for serial correlation and heteroskedasticity in regression residuals”
- 反例（低 Elo，基本不可自动化）：`SNT02387` Development Economics，Elo 411.9，rl_index -1.383：“Partner with government ministries, NGOs… to implement and evaluate [programs]”——这类任务要协调机构、拿受限数据，不适合做实验对象。

### 1.3 RL 可行性指数与 Elo 在哪个文件、什么列（实测表头）

文件：`data/task_dimensions.csv`，每任务一行，与 `tasks.csv` 顺序一致。

完整相关列（实测表头，37 列）：
- `rl_verification`、`rl_simulability`、`rl_feedback_density`：三项 RL 评分，各 1–10 分
- `rl_physical_gate_pass`：能否主要用数字手段完成（0/1，按时间占比）
- `rl_index`、`rl_index_equal`、`rl_index_core`：三项评分的第一主成分，`rl_index` 均值 0、标准差 1（TASK_DIMENSIONS.md 公式：`rl_index = (0.557·z_verification + 0.532·z_simulability + 0.638·z_feedback_density) / 1.541`）
- `elo_opus5`、`elo_opus5_se`：Claude Opus 5 完成该任务可能性的 Elo 评分及其标准误
- 另有 `cognitive_complexity`（0–4）、`physical_deployment`（0–4）、`regulatory_restriction`（0–4）、`mode_quantitative` 等

实测分布（7,262 行，Python csv 模块统计）：
- `rl_index`：最小 -2.809，三分位切点 -0.538 / 0.481，最大 2.388，缺失 0
- `elo_opus5`：最小 104.3，三分位切点 1299.3 / 1689.6，中位 1494.1，最大 3096.7，**缺失 1 行**；`elo_opus5_se` 中位 105.9
- Economics 子集（348 个）：`rl_index` 中位 0.47（最小 -1.60，最大 2.14），`elo_opus5` 中位 1599.7（最小 411.9，最大 3096.7）

**可以按三档筛，推荐切点（用全库三分位，不要用子领域均值）：**
- 高：`rl_index > 0.481` 且 `elo_opus5 > 1689.6`
- 中：`rl_index` 在 -0.538 至 0.481 之间，或 Elo 在 1299.3 至 1689.6 之间
- 低：`rl_index < -0.538` 且 `elo_opus5 < 1299.3`
- 必须同时加 `physical_deployment = 0` 过滤，否则会筛进要动手、要协调机构的任务。

两个关键限定（来源 TASK_DIMENSIONS.md）：
- **子领域级 `rl_index_subfields.csv` 不能直接当选择器。** 实测 Economics 全部 15 个子领域的 `rl_index` 都是负数（-0.406 至 -0.674），`rl_index_paper` 接近 0（-0.174 至 +0.07），因为“一般任务占了大部分工时且评分低，所有子领域的全工时 rl_index 都低于 0”。要用**任务级** `task_dimensions.csv`，不要用子领域均值。
- **Elo 不是成功率。** TASK_DIMENSIONS.md 原文意思：Elo 是“一个模型对另一个模型成功可能性的判断”，“没有经过 Opus 5 实际尝试这些任务的检验”，“描述的是某一时间点的 Claude Opus 5”，“评分是相对的：它说明哪些任务对 Opus 5 来说比其他任务更难，而不是 Opus 5 完成其中任何一个任务的可能性有多大”。另：95,040 次成对比较，中位每单元 20 次；随机分半相关性 0.87；中位标准误 106 分，“相邻任务的排序不可靠，相差几百分的任务才可靠”。**这意味着本项目的核心假设（Elo 能预测真实成功率）本身就是待验证的，不能当作已知事实。**

### 1.4 许可证（注意：仓库页面与 LICENSE 文件不一致）

- GitHub 仓库页面显示 License 为 “Other (NOASSERTION)”。
- 但实测 `https://raw.githubusercontent.com/lukasalthoff/scinet/main/LICENSE` 的正文是 **Creative Commons Attribution 4.0 International (CC BY 4.0)**，版权 2026 Cristian Alamos, Lukas Althoff，可分享、改编甚至商用，条件是署名、附许可证链接、注明修改。
- 结论：数据可用于本项目（含商用），但必须署名；正式使用前建议以 LICENSE 文件为准，并保留署名。

## 2. AI-Scientist-v3 运行要求：配置层已验证，完整运行在本机跑不通

来源：
- https://github.com/SakanaAI/AI-Scientist-v3 （README，772 stars，Apache-2.0，创建于 2026-10-11）
- 本机实测克隆：`git clone --depth 1 https://github.com/SakanaAI/AI-Scientist-v3.git` 成功；`examples/circpack/`、`examples/grpo/` 文件清单见下

### 2.1 最小任务 examples/circpack 需要什么

README “Recommended starting setup”：
- 默认配置：`claude` agent，所有阶段都在 Docker 里，CPU 任务 `examples/circpack`，**不需要 GPU**，需要一个 Claude 登录，能从头到尾跑出编译好的论文。
- 前置条件（README Install）：
  - Docker（`agsci run` 默认每个 agent 阶段都在 Docker 里），然后 `docker build -t agentic-scientist/agent-cli:latest -f src/docker/agent-cli/Dockerfile .`
  - Python ≥ 3.11 + uv，`uv sync` 生成 `.venv` 并安装 `agsci` 命令
  - API Key 写在仓库根目录 `.env`：Claude 默认需要 `CLAUDE_CODE_OAUTH_TOKEN` 或 `ANTHROPIC_API_KEY`；其他 agent 分别需要 `OPENAI_API_KEY` / `CODEX_API_KEY`、`GEMINI_API_KEY`、`CURSOR_API_KEY` 等
  - Agent CLI 已在镜像内；非容器运行时需另装所用 agent 的 CLI + Git + Node.js
- 默认预算（README）：3 轮想法、消融 5 次重复、事后分析 3 个；可缩减为 2 轮想法、消融 1 次重复、每次变体最多评估 2 次、事后分析 1 个来加速。
- **耗时与成本：README 没有给出 circpack 的 wall-clock 时间，也没有给出任何美元成本数字。不要编造。** 唯一与时间相关的硬数字在 circpack 评估器里：`examples/circpack/evaluate.py` 中 `PROGRAM_TIMEOUT_SECONDS = 5 * 60`（单个程序 5 分钟超时）。

### 2.2 examples/grpo 需要什么

- 预设 `configs/preset/grpo.yaml`：`container.gpu_count: 2`，`investigation.execution.gpu_evaluation: true`
- README §7：需要 2 块 GPU，vLLM 在一块上采样、另一块上训练；模型权重约 3 GB，需先跑 `uv run examples/grpo/download_model.py` 下载到 `examples/grpo/resources/`；并行 2 个 worker 则需要 4 块可见 GPU。
- **每次评估训练 1–2 小时**；harness 评估超时默认 7,200 秒，README 建议超时被截断时调高。
- 成本：README 未给数字；按“每次评估 1–2 小时 × 多轮想法 × 消融重复”估算，GPU 成本是本项目最大的开销项，必须先做小预算试跑再放大。

### 2.3 任务脚手架必须包含哪些文件

实测 `examples/circpack/` 文件清单：
- `task.md`：目标说明（实测内容：n=26 圆堆积，最大化单位正方形内圆半径之和，圆不重叠）
- `evaluate.py`：评估器，输出 `metrics.json` + `correct.json`，核心指标 `combined_score` = 半径之和（`aggregate_circle_packing_metrics`）
- `program_0/`：初始程序，含 `program_spec.toml`（`code_root = "src"`，entrypoint `program.py`）和 `src/program.py`
- `capture.py`：输出捕获
- `requirements.txt`：`numpy==2.4.2`、`scipy==1.17.1`
- `idea_example.json`、`rubrics_example.json`：想法与评分标准的示例格式

实测 `examples/grpo/` 在此基础上多出 `grpo_utils/`、`download_model.py`、`.agentic_task_ignore`。

README “What you get”：每次运行在 `results/<task>/<agent>/<run_id>/` 下写出固定结构：`task_drafting/`、`task/`（不可变的运行内任务快照）、`investigation/`、`ablations/`、`final_evaluation/`（密封最终评估）、`posthoc/`、`paper/`。

### 2.4 从简短设想自动生成脚手架：实验性，有明确限制

README §8（Draft a task from a research brief, experimental）：
- 只有 `task.md` 简述的任务目录会让 drafting 阶段写出初始程序、评估器和任务合同本身。
- “This works for simple tasks such as circle packing but is not yet robust: for larger tasks like the world-model or tabular distribution-shift examples it may fail to produce a scaffold that matches the full pipeline contract. Start from a shipped scaffold for anything beyond a small task, and check the drafting audit under `task_drafting/` when a draft is rejected.”
- 另：`docs/task_drafting.md` 的实际标题是 “Task drafting diagnostics”，讲的是草拟失败的诊断与恢复，不是脚手架文件清单；失败的草拟可从其设计与脚手架恢复，但恢复不得跳过验证、不得用旧的通过记录代替当前验证。
- **结论：不要依赖自动生成脚手架。因子任务的脚手架必须手写（task.md + evaluate.py + program_0），SciNet 任务只能作为选题输入，不能直接变成可运行的脚手架。**

### 2.5 本机实测：配置层通过，完整运行被挡住

实测命令与结果（均在 `/tmp/feasibility/ai-scientist-v3`，2026-11-27）：

1. `uv sync`：**部分失败**。scipy 1.17.1 安装时报错 `No space left on device (os error 28)`，原因是 `/tmp` 只有 512 MB 且已满（见 §0）。但 `.venv/bin/agsci` 已生成且 `--help` 可用（命令列表：run / investigate / doctor / inspect / review）。
2. `agsci doctor examples/circpack`：**16 ok、11 warnings、2 failures**。
   - FAIL：`docker not found on PATH`；`docker daemon: docker CLI is not installed`
   - WARN：`nvidia-smi not found`（仅 CPU 预设可无 GPU 运行）；`claude` / `cursor-agent` / `opencode` / `gemini` / `pi` 均不在 PATH；`autoillustrate` 不在 PATH；`.env` 不存在；`credentials claude: nothing set`（需 `CLAUDE_CODE_OAUTH_TOKEN` 或 `ANTHROPIC_API_KEY` 等）
   - OK：python 3.12.3、git 2.43.0、node v24.22.1、**codex-cli 0.164.0-alpha.9 已安装**（`/opt/hatch-image/bin/codex`）、pipeline 配置可组合、`task circpack: scaffold ready`、`required gpus: none`
   - 临时存储：`/var/tmp`，剩余 2,146,357,248 字节（约 2.1 GB）
3. `agsci run examples/circpack --dry-run`：**退出码 0**。6 个阶段（task_drafting → investigation → ablations → final_evaluation → posthoc → paper）均以 0.0 秒“完成”，只打印命令预览、不执行实验。证明**配置层、任务快照、命令生成都通**，但**不证明实验能跑**。
4. `agsci doctor examples/grpo preset=grpo`：**FAIL `required gpus: task needs 2; nvidia-smi not found`**，另有 Docker 与 credentials 的 FAIL/WARN 同上。
5. 安全提示（README 原文意思）：Agentic Scientist 以完整工具权限（Headless `--allow yolo`）启动 coding agent，可运行任意命令并继承你给它的 API Key，只应在 Docker 镜像内运行，只跑可信的任务与来源，分享运行目录前要检查日志（日志可能回显文档内容与路径）。

**本机完整运行被挡住的三件事（按优先级）：Docker 缺失（默认容器模式的硬性要求）、Claude 凭据缺失（默认 agent）、grpo 还需要 2 块 GPU。** 其中 codex 已装在本机上是一条备选路（agent.name=codex），但同样需要 `OPENAI_API_KEY` 或 `CODEX_API_KEY`，本机也没有。uv 缺失已解决（可安装，见 §0），/tmp 空间不足是测试环境的人为限制——把仓库克隆到 `~/workspace`（149 GB 空余）下再 `uv sync`，scipy 安装失败大概率消失，这一点未在本机重测，应在 MVP 第 1 天复核。

## 3. ai-factor-lab 兼容性：审计层可直接映射，但有三个明确缺口

来源：
- https://github.com/Joe-rq/ai-factor-lab （README，Apache-2.0，创建于 2026-10-31，5 次提交）
- 本机实测克隆：`git clone --depth 1 https://github.com/Joe-rq/ai-factor-lab.git` 成功

### 3.1 合成后端怎么跑（实测）

README Quickstart：Python 3.11+、uv，`uv sync` 后 `uv run python examples/synthetic/run_demo.py`，声称“不到 1 秒”。

本机实测（未用 uv，直接用系统 Python 3.12.3，零运行时依赖，`run_demo.py` 开头有 `sys.path.insert` 允许不安装直接跑）：
- 命令：`python3 examples/synthetic/run_demo.py`
- 耗时：**0.994 秒**（`real 0m0.994s`），与 README 一致
- 退出码：0
- 输出：prereg digest `e61fdc0f391a96c5e5fc7646762822185790bca032399bb7f964e735537bace0`；fields 30，candidates 100；结果表与 README 一致，关键行：`f_00 4.006 / 3.767 / 0.485 recognized`、`rank(f_00) 3.748 / 3.369 / 0.390 recognized`、`rank(f_29) 0.208 / 0.035 / 0.591 no_value`、`rank(f_28) n/a / n/a / 0.000 operational_error`
- 结局统计（实测）：recognized 3、effective_negative 49、no_value 47、operational_error 1、pending 0
- 阳性对照（实测）：`rank(f_29) -> no_value`，符合预期（未被误认）
- 安装 uv 后复测：`uv sync` 退出 0（7.9 秒），`uv run pytest` **34 passed in 1.74s**，`scripts/check-structure.py` 通过，`ruff check .` 全部通过。注意：系统 Python 直接跑 `pytest` 会报 `No module named pytest`，这是环境问题不是代码问题，用 `uv run pytest` 即可。

合成世界（实测 `src/afm_core/synthetic.py`）：
- 30 个字段，各为 AR(1)，单位平稳方差，持续性 0.5；默认 1000 天，种子 20261031，噪声 sigma 0.010
- 真实收益：`ret[t+1] = 0.003 * (f_00[t] - 0.75 * f_01[t]) + noise`
- 表达式语言极小：`term (('+'|'-') term)*`，`rank(X)` 为 60 天滚动百分位（映射到 [-1,1]），其余写法直接报 operational error
- 无前视：仓位取自 t 时刻信号，收益为 t 到 t+1；前 60 天仅作 warm-up
- 指标：sharpe、fitness、turnover、returns、mean_pnl；fitness = sharpe × sqrt(|annual_return| / max(turnover, 0.125))

### 3.2 映射表：ai-factor-lab → AI-Scientist-v3

| ai-factor-lab（实测文件） | 映射到 AI-Scientist | 映射方式 | 状态 |
|---|---|---|---|
| Preregistration（`src/afm_core/prereg.py`）：冻结的 Gate dataclass，含 metric / op / threshold / kind，哈希后写入 plan，改规则需留书面理由 | `task.md` 中的 rubric + `evaluate.py` 的门禁合同 | 把 prereg 的 4 个 Gate（sharpe_floor ≥2.0、fitness_floor ≥2.0、turnover_cap ≤0.80、direction mean_pnl >0）原样写进 `evaluate.py`，并把 prereg digest 写进任务快照 | **可直接映射** |
| Gates（`src/afm_core/gates.py`）：`evaluate()` 返回每门三态 `pass / fail / not_measured`，裁决优先级 fail > not_measured > pass | `evaluate.py` 的 `correct.json` / `metrics.json` | 需要一个适配层：把三态裁决转成 AI-Scientist 的 `combined_score`（建议用密封期 Sharpe）与 `correct`（仅 verdict==pass 为 true） | **需写适配层，见缺口 1** |
| Ledger（`src/afm_core/ledger.py`）：SQLite，五张表 candidates → plans → attempts → observations → outcomes；结局不可 UPDATE/DELETE；plan 必须注明 prereg digest | `results/<task>/<agent>/<run_id>/` 运行包 + investigation 记忆 | Ledger 作为**额外**的审计层，与 AI-Scientist 自带的运行目录并存；必须定好唯一事实来源，避免两套记录打架 | **可映射，但需定归属** |
| Candidate fingerprint（`src/afm_core/identity.py`）：表达式空白归一化 + 设置默认化/大写，`CAND-` + SHA-256 | program 版本标识 | 对每个候选 program 文件算 SHA-256，写入 Ledger 与 investigation 记录 | **可直接映射** |
| Positive controls（README + `run_demo.py`）：`rank(f_29)` 必须不被认可（已知无线性 edge，已做 in-sample 正交化），`rank(f_28)` 零方差必须判 operational_error；若阴性对照被认可则退出非零 | `evaluate.py` 的 required-baseline 检查（AI-Scientist 的 task_drafting 也有 required-baseline 概念） | 把两个对照写进 `evaluate.py` 的前置检查，不通过则整个评估判 operational_error | **可直接映射** |
| Synthetic platform（`src/afm_core/synthetic.py`）：`simulate(expression)` 返回 metrics | `evaluate.py` 的核心 | `evaluate.py` 直接 import `afm_core.synthetic.SyntheticPlatform` 并调用 `simulate()`，再把 metrics 交给 `gates.evaluate()` | **可直接映射** |

### 3.3 三个明确缺口（均已实测代码确认）

1. **没有时间切分 / 密封留出集。** 全仓库 grep `holdout / time split / train-test / out-of-sample`：`synthetic.py` 里只有 “in-sample” 一词（指阴性对照的 in-sample 正交化）和 “no lookahead”；`docs/verification.md` 与 `docs/case-study.md` 把 out-of-sample 当作待检验的问题提出来，没有实现。`simulate()` 在全部 1,000 天上算指标。**要映射成 AI-Scientist 的密封最终评估，必须新增：前 600 天 in-sample、后 400 天 sealed 的切分，并把 `combined_score` 定义为密封期 Sharpe。** 这是 MVP 必须先补的第一行代码。
2. **没有交易成本、没有回撤、没有 IC。** 指标只有 sharpe / fitness / turnover / returns / mean_pnl。turnover 只是报告值，fitness 公式里用 `max(turnover, 0.125)` 做分母惩罚，但没有按成本扣减 PnL，也没有最大回撤。结论只能是“在无成本合成世界里通过门禁”，不能读成“真实可交易”。
3. **合成世界只有一个植入信号，表达式语言极小。** 真实收益只由 `f_00 - 0.75·f_01` 驱动，其余 28 个字段基本是噪声；表达式只支持 `+ / - / rank()`。这对验证流水线是优点（能明确知道“应该发现什么”），对证明真实 alpha 是缺点：Agent “发现” `f_00` 只是找回了植入信号。且 AI-Scientist 的想法必须被约束在这个小语言内，否则 `evaluate.py` 会直接报 operational error——这个约束要在 `task.md` 里写死。

另：README 明确声明与 WorldQuant 无关联，无平台数据、alpha 表达式、账号信息或凭据，无平台集成与自动化，无真实市场数据，无投资建议。本项目沿用合成后端即符合该边界。

## 4. 最小验证测试：已做的（全部可复现）

| # | 测试 | 命令（本机实测） | 结果 |
|---|---|---|---|
| 1 | ai-factor-lab demo | `cd /tmp/feasibility/ai-factor-lab && python3 examples/synthetic/run_demo.py` | 通过，0.994 秒，退出 0，100 个候选，recognized 3 / effective_negative 49 / no_value 47 / operational_error 1；阳性对照 `rank(f_29) -> no_value` |
| 2 | ai-factor-lab 测试与检查 | `uv sync`（7.9 秒，退出 0）；`uv run pytest`（34 passed in 1.74s）；`check-structure.py` 通过；`ruff check .` 全部通过 | 通过（注：系统 Python 无 pytest 模块，需用 `uv run pytest`） |
| 3 | SciNet 数据下载与统计 | `curl` 下载 `tasks.csv / task_dimensions.csv / task_time.csv / rl_index_subfields.csv`；Python csv 统计行数、列名、分布、三分位、关键词 | 通过，数字见 §1；tasks 7,262 行、dimensions 7,262 行、subfields 318 行均与 README 一致 |
| 4 | AI-Scientist 克隆与脚手架核对 | `git clone --depth 1 AI-Scientist-v3`；核对 `examples/circpack/` 与 `examples/grpo/` 文件清单、`task.md`、`program_spec.toml`、`grpo.yaml` | 通过，清单见 §2.3 |
| 5 | AI-Scientist 配置层 | `.venv/bin/agsci doctor examples/circpack`；`.venv/bin/agsci run examples/circpack --dry-run` | 配置层通过：doctor 16 ok / 11 warnings / 2 failures；dry-run 退出 0，6 阶段均 0.0 秒（只预览命令） |
| 6 | AI-Scientist 完整运行 | 未运行（也未假装运行） | **未通过，被挡住**：Docker 缺失（2 个 FAIL）、Claude 凭据缺失、grpo 需 2 块 GPU（FAIL `required gpus: task needs 2; nvidia-smi not found`）；`uv sync` 时 scipy 因 `/tmp` 已满安装失败（见 §0） |

没有创建任何 GitHub 仓库，没有改动用户 GitHub 上的任何内容。所有写操作只发生在 `/tmp/feasibility/`（临时测试目录）与本机 `~/.local/bin/uv`（安装 uv）。

## 5. 可行性 verdict：有条件可行

**有条件可行。** 三个环节中两个已实测跑通，一个只验证到配置层：

- **SciNet 选任务层：已验证。** 数据公开、可下载、可按任务级 `rl_index` / `elo_opus5` / `physical_deployment` 筛出高/中/低三档；但要注意：没有现成的“量化因子”任务，必须人工把通用研究任务映射成因子任务；Elo 是模型对模型的判断，不是成功率。
- **ai-factor-lab 审计层：已验证。** demo 0.99 秒跑通，34 个测试全过，Ledger / 预注册 / 三态门禁 / 阳性对照均可直接映射成 AI-Scientist 的脚手架；但必须先补时间切分（密封期），否则“密封评估”无从谈起。
- **AI-Scientist 执行层：只验证到配置层。** `agsci doctor` 与 `--dry-run` 通过，但完整运行在本机被 Docker、凭据、GPU 三件事挡住，未验证。grpo 路线在本机完全不可行；circpack 路线在一台有 Docker + 一个 agent Key 的主机上即可验证。

也就是说：**这个项目作为“验证 SciNet 预测 + 搭建可审计流水线”的研究是可行的；作为“直接跑出能赚钱的因子”则不在验证范围内，也不应该这样宣传。**

## 6. 最大的 5 个风险

1. **Elo ≠ 成功率，验证目标本身未经检验。** Elo 是 Claude Haiku 5.5 对 Claude Opus 5 的成对比较经 Bradley–Terry 模型得到的相对排名，从未用 Opus 5 实际跑任务检验过；中位标准误 106 分，相邻任务排序不可靠。即使流水线完美，Elo 与真实成功率的相关性也可能接近零——这本身就是研究问题，不能当作前提。
2. **SciNet 里没有“因子挖掘”任务，映射是人工的、也是最容易作弊的环节。** 从“描述收益序列的分布特征”这类通用任务跳到“写一个 rank(f_00) 表达式”，中间需要人定义任务、写评估器、定门禁。如果映射做得松，验证就会变成“自己出题自己答”。
3. **合成世界太简单，会高估流水线。** 单一植入信号、1,000 天、零成本、无回撤、无多 regime。找回 `f_00` 只能证明流水线诚实，不能证明它能在真实市场发现 alpha。任何“Sharpe 4.0”式的数字都必须标注“合成、无成本、单 regime”。
4. **完整运行的硬性依赖不在本机。** Docker 缺失、API Key 缺失、grpo 需 2 块 GPU；README 不给任何成本数字，grpo 每评估 1–2 小时，12–20 个任务 × 多轮想法 × 消融的 GPU / API 账单必须先做小预算试跑再放大，否则容易失控。
5. **两套审计体系打架与范围蔓延。** AI-Scientist 自带密封评估、运行包、版本化，ai-factor-lab 再加一套 Ledger 与预注册，若不定好唯一事实来源，会出现两套记录不一致；同时自动生成脚手架是实验性的（大任务可能失败），脚手架必须手写，工作量比“让 Agent 自己写”大得多。

## 7. 1 天能做完的最小验证测试（MVP 步骤）

目标：一天结束时回答“这条链路到底通不通”，而不是“因子赚不赚钱”。建议把仓库克隆到 `~/workspace`（不要用 `/tmp`，512 MB 会满）。

**上午（约 2 小时）：选任务**
1. 在 `~/workspace` 下新建本地目录（不要先建 GitHub 仓库），下载 SciNet `tasks.csv` 与 `task_dimensions.csv`。
2. 用 Python（标准库 csv 即可）过滤：`field == 'Economics'`，`subfield` 在 {Finance & Financial Economics, Econometrics}，`physical_deployment == 0`，按 `rl_index` 与 `elo_opus5` 的全库三分位（rl: -0.538 / 0.481；Elo: 1299.3 / 1689.6）各取高/中/低 3 个任务，共 9 个，输出一张表：task_id、任务原文、subfield、rl_index、elo_opus5、elo_opus5_se。
3. 人工过一遍这 9 个任务：删掉任何需要拿受限数据、协调机构、做实地工作的任务，补一个可直接写成因子表达式的替补。

**中午（约 2 小时）：补缺口 + 搭一个脚手架**
4. 在 ai-factor-lab 的本地副本里给 `SyntheticPlatform.simulate()` 加一个可选参数：`split_day=600`，前 600 天算 in-sample 指标，后 400 天算密封期指标；`combined_score` 定义为密封期 Sharpe。
5. 手写第一个 AI-Scientist 脚手架 `tasks/factor_synth/`：`task.md`（目标：找回或超越基线因子，门禁见预注册）、`evaluate.py`（import `afm_core`，调 `simulate()`，调 `gates.evaluate()`，输出 `metrics.json` / `correct.json`，`correct` 仅当 verdict==pass）、`program_0/`（基线表达式 `rank(f_00)`）、`requirements.txt`（本机零依赖，可为空或只列标准库）。
6. 不用 AI-Scientist，直接跑 `evaluate.py` 在 3 个输入上：基线 `rank(f_00)` 应判 recognized；阴性对照 `rank(f_29)` 应判 no_value；零方差 `rank(f_28)` 应判 operational_error。3 个全对才算脚手架通过。

**下午（约 2 小时）：打通 AI-Scientist 配置层**
7. 到一台有 Docker 的主机（或在本机安装 Docker），设置一个 agent Key（本机已装 codex-cli 0.164.0，可用 `agent.name=codex` + `OPENAI_API_KEY`/`CODEX_API_KEY`；或 Claude + `ANTHROPIC_API_KEY`）。
8. 在 `~/workspace` 下的 AI-Scientist-v3 副本里跑 `agsci doctor tasks/factor_synth`，要求 0 个 FAIL；再跑 `agsci run tasks/factor_synth --dry-run`，要求退出 0。
9. 做一次最小真实运行：`max_idea_cycles=2`、消融 1 次重复、事后分析 1 个，记录耗时与 API 花费，检查 `results/` 里是否出现密封评估与论文草稿。

**收尾（约 1 小时）：写 1 页 verdict**
10. 写一份预注册（冻结 Gate 与成功标准）+ 1 页报告：3 个试点任务的预测 Elo vs 实际密封 Sharpe，以及 go / no-go 判断——只有当“高 Elo 任务的密封 Sharpe 系统性高于低 Elo 任务”时，才值得把任务数从 3 个扩到 12–20 个；否则先停下来修映射，而不是放大运行。

## 附：关键来源清单

- SciNet README 与数据字典：https://github.com/lukasalthoff/scinet
- SciNet TASK_DIMENSIONS.md（RL 指数公式、Elo 方法与局限）：https://github.com/lukasalthoff/scinet/blob/main/TASK_DIMENSIONS.md
- SciNet 数据（实测下载）：https://raw.githubusercontent.com/lukasalthoff/scinet/main/data/tasks.csv 、`data/task_dimensions.csv`、`data/rl_index_subfields.csv`
- SciNet LICENSE（CC BY 4.0）：https://raw.githubusercontent.com/lukasalthoff/scinet/main/LICENSE
- AI-Scientist-v3 README：https://github.com/SakanaAI/AI-Scientist-v3
- AI-Scientist-v3 任务脚手架：`examples/circpack/`、`examples/grpo/`、`configs/preset/grpo.yaml`（同仓库）
- AI-Scientist-v3 任务草拟诊断：`docs/task_drafting.md`（同仓库）
- ai-factor-lab README：https://github.com/Joe-rq/ai-factor-lab
- ai-factor-lab 合成后端与审计模块（实测代码）：`src/afm_core/synthetic.py`、`src/afm_core/gates.py`、`src/afm_core/prereg.py`、`src/afm_core/ledger.py`、`examples/synthetic/run_demo.py`（同仓库）
