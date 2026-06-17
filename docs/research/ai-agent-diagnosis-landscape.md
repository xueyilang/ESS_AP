# 通用 AI Agent 故障诊断范式 — 行业全景综述

> **定位**：中立的行业全景综述，不强绑定具体项目。聚焦 LLM/AI Agent 驱动的诊断与运维系统在
> **时间维度、运行数据、AI 接入、Agent 人机协同** 四个关键维度上的工程做法与现状。
> 覆盖并对照 AIOps、可观测性（observability）、根因分析（RCA）、事件响应（SRE incident response）、
> 工业 IoT 时序故障诊断等领域。
>
> **方法**：多角度并行检索（6 个角度）→ 抓取 28 个来源 → 抽取 136 条可证伪声明 → 每条 3 票对抗式验证
> （需 2/3 反驳才剔除）→ 25 条进入终审，25 条全部确认、0 条被推翻 → 合并语义重复后保留 12 项结论。
> 调研日期：2026-06-17。所有结论均附来源，争议处保留 caveat。

---

## 0. 一页纸结论（TL;DR）

通用 AI Agent 故障诊断/运维领域已围绕四个维度形成**可辨识的工程范式**，但整体仍处于"中等准确率、人在环为主、尚无 holistic 方案"的阶段：

1. **时间维度**：成熟做法是从原始 trace（`timestamp + span id`）重建事件时间线/调用图，把异构数据模态放进**统一的时间/因果上下文**，再做"假设检验与情景构建"。跨源对齐中**时区/夏令时**是与时钟漂移并列但独立的误差类别，量级是"**小时级**"，仅在存 local time 而非 UTC 时出现——是最易错的工程点。

2. **运行数据**：行业共识是 metrics/logs/traces **不能原样喂进 LLM**（三大障碍：多模态输入约束、上下文窗口限制、动态依赖图）。因此普遍先做**特征化/分级融合**，或**委托 LLM 生成代码**去处理超长 telemetry，让 LLM 专注推理。

3. **AI 接入**：主流是 **ReAct 式工具调用 + 基于历史工单的 RAG/案例检索（precedent-driven）**，辅以**拓扑/因果图构建 + 图遍历**（PC 算法 + random walk）定位根因。值得注意：ReAct 动态取证在 RCA 正确率上**并未跑赢**静态检索基线（35% vs 39%），其价值在更高精度/更低幻觉。

4. **人机协同**：从 AIOps **四级自动化成熟度阶梯**（仅最高级移除人工）到具体的 *Human Interaction Tool* / UI 介入控件，**human-in-the-loop 是当前共识而非完全自治**。

5. **现状基线**：即便在专门 benchmark 上，最佳方法也只是中等准确率（RCAEval `Avg@5` 0.46–0.54；RCACopilot micro-F1 0.766 但 macro-F1 仅 0.533）。原始作者明确表示"仍需进一步研究以发展出 holistic RCA 方案"。

---

## 1. 时间维度：时间线重建、跨源对齐、时序/因果推理

### 1.1 事件时间线重建是诊断的基本动作

成熟范式不把"当前快照"作为诊断对象，而是**重建出的有序事件时间线**。在可观测性领域，trace 记录包含两个必需部分——`timestamps` 与 `span id`——据此可从 trace 日志重建调用图；更重要的是，**tracing 数据使得把不同数据模态放进同一上下文成为可能** [4]。

在更一般的事件重建方法学中（数字取证 SoK [8]），其核心被定义为"**时序排序与关联（temporal sequencing and correlation）**"：
- 建立事件的精确顺序，跨不同时间线分析其关系，以揭示**因果链、顺序依赖、并发活动**；
- 进而支撑"**假设检验与情景构建**"——构建并不断精炼可能的解释，**排除与证据冲突的解释**。

> **要点**：时间线驱动的诊断 = "有序事件序列 + 因果候选 → 假设生成与排除"。这一范式在 AIOps/SRE 与取证两条独立来源中相互印证。
> *置信度：高（3-0，合并自两条独立来源）。来源 [4][8]。*

### 1.2 跨源时间对齐是最关键、最易错的工程点

时间戳在**格式、分辨率、UTC-vs-local** 上各不相同，**必须先归一化** [8]。SoK 把时间误差拆成三个**独立**类别：

| 误差类别 | 量级 | 触发条件 |
|---|---|---|
| Clock skew（时钟偏差） | 秒级 | 设备时钟不同步 |
| Clock drift（时钟漂移） | 秒级 | 时钟速率不一致 |
| **Time zone / DST changes（时区/夏令时）** | **小时级** | **仅当存储 local time 而非 UTC 时** |

原文明确："*incorrect handling of local time vs. UTC can disrupt the sequencing of events, particularly in global systems where data spans multiple time zones*"；且时区误差"*range is significantly larger, i.e., hours instead of seconds … typically this is only relevant where local time is stored … rather than storing UTC*" [8]。

> **工程含义**：跨源 join 与事件排序前统一到 UTC、避免手写固定偏移、特别警惕冬夏令时切换窗口。错一小时即可打乱因果顺序。这是领域中立的方法学原则，被电子取证、数据库工程、可观测性（OpenTelemetry/Sentry）多源独立佐证。
> *置信度：高（3-0，合并自 2 条声明）。来源 [8]。*

---

## 2. 运行数据：为什么不能直接喂 LLM，以及怎么喂

### 2.1 三大障碍：原始 telemetry 不能原样进 LLM

TAMO [9] 明确指出现有 LLM-based 方法面临三个并列挑战：

1. **多模态输入约束（multi-modality input constraint）**：metrics/logs/traces 需映射为文本，"*leading to information loss, especially for time-series data*"；
2. **上下文窗口限制（context window limitation）**："*struggle to process the massive amounts of real-time monitoring data due to fixed-length context windows*"；
3. **动态依赖图（dynamic dependence graph）**：静态预训练 LLM "*struggle to model the dynamic service dependencies*"。

> 这是"为什么要在 LLM 之前做特征化/聚合"的根本动因。多个独立镜像（IEEE Xplore / alphaXiv / ResearchGate）佐证同样的三障碍。
> *置信度：高（3-0）。来源 [9]。*

### 2.2 两种主流"喂数据"工程手法

**(a) 推理前显式分级/融合**——把 metrics/logs/traces 整合成**紧凑证据上下文**而非原始拼接。RC-LLM [7] 采用"残差式分层融合"：以 trace 为锚 → 匹配 metric → 再 log（`E = A_trace ⊕ A_metric ⊕ A_log`），强调"*the extracted data are not directly concatenated. Instead, a hierarchical integration mechanism inspired by residual connections is adopted*"，融合后再用 LLM 的上下文推理能力建模"时序与跨微服务的因果依赖"。

**(b) 让 LLM 生成代码做数据处理**——OpenRCA [1] 的 RCA-agent（Controller–Executor / ReAct 两体）："*By using Python for data retrieval and analysis, the model avoids processing overly long contexts, enabling it to focus on reasoning and scalable for extensive telemetry.*" Executor 由 LLM 生成代码并在 IPython kernel 执行，traceback 回灌修复。

> *置信度：高（3-0，合并自 3 条声明）。来源 [1][7]。*
> ⚠️ **Caveat**：RC-LLM [7] 为 CCF AIOps 2025 挑战赛投稿（**非同行评审**，自报 48.25% **无外部基线**）。本报告**仅引用其方法/框架描述，不引用其性能数字**。

### 2.3 标准化 benchmark 的"三模态"数据约定

| Benchmark | 系统/规模 | 数据模态 | 备注 |
|---|---|---|---|
| **OpenRCA** [1] (ICLR'25, 微软+清华+CUHK) | Telecom/Bank/Market 三系统，335 故障，68GB+ | KPI 时序 + 依赖 trace 图 + 半结构化日志 | 称"企业软件系统"更准确，非字面 live production |
| **RCAEval** [2] (FSE'26/WWW'25/ASE'24, 同行评审) | RE1/RE2/RE3 三数据集，735 故障，11 故障类型（4 资源+2 网络+5 代码级） | 多源 telemetry，支持 metric-/trace-/多源 RCA | RE1(375) 仅 metrics；RE2(270)/RE3(90) 才三模态齐全 |

> **行业共识**：metrics + logs + traces 三模态采集是 RCA benchmark 的事实标准。
> *置信度：高（3-0，合并自 4 条声明）。来源 [1][2]。微妙处：'三模态齐全'在 RCAEval 层面只对 RE2/RE3 成立，非每个数据集。*

---

## 3. AI 接入：LLM 如何接入诊断系统

### 3.1 现状基线：中等准确率，尚无 holistic 方案

- **RCAEval** [2]：15 个可复现基线中，CIRCA / RCD 的最佳 `Avg@5` 仅 **0.46 / 0.54**；原文："*Existing methods mostly obtain moderate results … further research is needed to develop a holistic RCA solution.*"（注：0.46/0.54 来自 RE2/Train-Ticket 子集预实验，评估 11/15 方法）。
- **ReAct 动态取证未跑赢静态检索**：微软 RCA-agent [3]（FSE 2024 industry，100 条真实事件人工评估）："*CoT and RB (k=10) have an accuracy of 39%, followed by ReAct S+Q BM25 at 35%.*" 即 ReAct 动态收集诊断信息**未带来正确率提升**；但论文同时称 ReAct **精度最高、幻觉最低**（66% 错误是保守的"信息不足"而非乱答）。

> *置信度：高（3-0，合并自 2 条声明）。来源 [2][3]。*
> ⚠️ **Caveat**：ReAct 与基线的工具访问权不完全对等，非严格受控实验；结论应理解为"动态取证未带来正确率提升"，而非"ReAct 更差"。

### 3.2 机制一：ReAct 式工具调用 / function calling

Agent 交替产生 `thought`（推理步）与 `action`（从**固定工具集**中选取）："*The action space consists of a fixed set of tools available to the agent*" [3]。ReAct 至今仍是 LLM 与诊断服务/数据接口对接的标准范式。
> *置信度：高（3-0）。来源 [3]。*

### 3.3 机制二：RAG / case-based reasoning（先例驱动）

构建**历史事件报告检索库**（含已知根因），用新工单的标题+描述检索 top-k 相似历史事件作为 few-shot/先例 [3]（Sentence-BERT 稠密 + BM25 稀疏）。

完整系统 **RCACopilot** [5]（EuroSys 2024，微软真实事件）进一步：按 alert type 匹配 handler → 聚合运行时诊断信息 → 预测根因类别 → 生成解释性叙述。"*achieves RCA accuracy up to 0.766*"（一年 Microsoft Transport 服务 653 事件）。

> *置信度：高（3-0，合并自 3 条声明）。来源 [3][5]。*
> ⚠️ **Caveat**：RCACopilot 的 0.766 实为 **micro-F1**，**macro-F1 仅 0.533**——0.766 是作者自选的有利头条数字，引用时须区分。

### 3.4 机制三：知识图谱 / 图检索 + 图遍历

把 RCA 形式化为**构建服务/指标的拓扑或因果图**，再遍历定位根因 [4]：
- 图来源：领域知识手搭，或用**因果发现**自动估计——"*The most popular causal discovery algorithm applied in RCA is the well-known PC-algorithm*"；
- 定位：**random walk**（"*the nodes visited the most frequently are the most likely to be the root causes*"）、page-rank 等。

> 这是 AIOps/RCA 的共识方法，被邻近综述（arXiv:2408.00803）佐证。"决策树退化为图节点上的局部前向检查""从工程师手搭骨架起步 + 自动因果发现校准"在此范式下有直接对应。
> *置信度：高（3-0）。来源 [4]。*

### 3.5 机制四：LLM 嵌入诊断 pipeline 多阶段（不止生成最终答案）

工业时序故障诊断方法 **LLM-TSFD** [10] 给 LLM 四个**显式角色**："*managing the data pipeline, correcting causality, controlling model management, and making decisions about diagnostic results*"；其 AI 集成机制是**面向时序数据的定制 prompt 结构/上下文工程（task-driven）**，而非微调（"*it presents a prompt structure designed for fault diagnosis of time series data, enabling the large language model to realize task-driven*"）。
> *置信度：高（claim [13] 3-0；claim [14] 2-1）。来源 [10]（LLM-TSFD, Expert Systems with Applications vol.264, 125861）。*
> ⚠️ **Caveat**：full-text prompt 设计在付费墙后，"非微调"是基于摘要的合理推断（claim 仅 2-1 通过）；PLOS One 独立佐证"为时序数据故障诊断专门设计 prompt 结构"。

---

## 4. Agent 人机协同：自动化分级、介入控件、信任边界

### 4.1 自动化成熟度是四级阶梯，仅最高级移除人工

AIOps 综述 [4] 把成熟度分为四级：

| 级别 | 人的角色 |
|---|---|
| **Manual Ops** | 全人工 |
| **Human-centric AIOps** | 以人为中心，AI 辅助 |
| **Machine-centric AIOps** | "*Humans are mostly hands-free but need to participate in the human-in-the-loop process to help fine-tune … domain experts need to provide feedback or labels for AI-made decisions.*" |
| **Fully-automated AIOps** | "*full automation with minimum or zero human intervention.*" |

> **共识**：human-in-the-loop 是当前主流，完全自治仅在最高级。给"按严重性/风险分档决定人工介入强度"提供了成熟度框架参照。
> *置信度：高（3-0）。来源 [4]。微妙处：HITL/fine-tune/feedback-labels 语言具体挂在 machine-centric 级；把描述性成熟度阶梯称作"决策框架"略夸大。Virtana / TM Forum 成熟度模型佐证。*

### 4.2 具体交互实现：介入控件 + 显式反馈回灌

微软 RCA-agent [3]（Sec 7.5 经验/建议）给出可落地的人机协同控件：
- **Human Interaction Tool**：让 agent 主动向值班工程师（OCE）请求诊断数据；
- **UI 控件**：让 OCE "*interject the agent action steps, manually verify tool executions and provide explicit feedback*"。

> 四要素 1:1 对应"审核 / 纠偏 / 责任边界 / 信任校准"。沉淀"人对 agent 建议改了什么、为什么"这类**人的决策标签**，在此有直接工程落点。
> *置信度：高（3-0）。来源 [3]。微妙处：原文将其作为部署中的"新增/建议"而非已完整评测的生产特性，且为 arXiv 预印本。*

### 4.3 业界实践信号（practitioner）

Google SRE 公开了"用 agentic AI 改进运维"的实践 [11]；incident.io [12]、Datadog LLM Observability [13]、Grafana + OpenTelemetry [14] 等给出了 AI SRE / LLM 可观测性的工程指引——共同基调仍是 **AI 增强 + 人保留控制权**，而非端到端无人化。

---

## 5. 局限与时效性（Caveats）

1. **领域迁移风险**：多数 LLM-RCA 来源集中于**云原生/微服务运维**（OpenRCA、RCAEval、RCACopilot、TAMO、RC-LLM、微软 RCA-agent）。其"服务依赖图"迁移到硬件/物理设备（如电气/电池物理因果链）是**类比而非同域验证**。
2. **跨域方法学来源**：最贴合"时间线/时区"的两条强论据出自**数字取证 SoK [8]** 与 **AIOps 综述 [4]**，均为领域中立的方法学原则——是跨域移植，但时间戳归一化/UTC 最佳实践被取证、数据库工程、可观测性多源独立佐证，可信度高。
3. **性能数字须谨慎**：RCACopilot 0.766 = micro-F1（macro-F1 仅 0.533）；RCAEval 0.46/0.54 来自子集预实验非全 15 基线；RC-LLM 48.25% 为非同行评审挑战赛投稿且无外部基线（本报告不引用其性能）。
4. **付费墙推断**：LLM-TSFD 的"非微调"机制部分在付费墙后，为基于摘要的合理推断（claim 仅 2-1 通过）。
5. **非严格对照**：微软 RCA-agent 的 ReAct vs 检索基线工具访问权不对等，35% vs 39% 应理解为"动态取证未带来正确率提升"。
6. **时效**：核心论据跨 2023–2026，LLM-agent 演进极快，benchmark SOTA 数字会过时；但本报告引用的多为**架构范式 / 问题框定 / 成熟度分级**等相对稳定的描述性结论。

---

## 6. 行业空白与待解问题（Open Questions）

1. **物理级联故障 vs 软件依赖图**：图传播 + random walk 方法在物理/硬件因果链（如设备级级联故障）上的迁移效果如何？现有 benchmark 全部基于软件服务依赖图，缺乏物理设备级联故障的对照证据。
2. **"故障 vs 意图"工单分流**：所有调研到的 RCA 系统都假设输入是"故障/incident"，未覆盖"配置意图"类工单的接诊路由——这是当前 RCA 文献的空白。
3. **动作分级 ↔ 自动化成熟度的量化映射**：AIOps 四级成熟度是**描述性阶梯**，未给出"何时 agent 自主 vs 何时人工介入"的可操作阈值或信任校准指标。
4. **验证-回灌闭环**：调研到的 RAG/case 检索均使用**已标注根因**的历史库，但"动作后故障是否复发"的**自动验证 → 有效性标签 → 回灌知识库**机制在文献中未见系统化方法。

---

## 7. 来源清单（References）

> 质量标注：`primary` = 论文/官方文档/基准代码库；`blog` = 厂商/从业者博客。每条标注被验证声明数。

**核心学术 / 基准来源（primary）**

- **[1] OpenRCA** — *Can Large Language Models Locate the Root Cause of Software Failures?*（微软 + 清华 + CUHK，ICLR 2025 基准）。https://github.com/microsoft/OpenRCA ｜ 支撑 5 项声明
- **[2] RCAEval** — 微服务 RCA 可复现基准（FSE'26 / WWW'25 / ASE'24，同行评审）。https://arxiv.org/abs/2412.17015 ｜ 支撑 5 项
- **[3] Microsoft RCA-agent** — ReAct + 检索基线 + Human Interaction Tool（FSE 2024 industry，100 条真实事件）。https://arxiv.org/html/2403.04123v1 ｜ 支撑 5 项
- **[4] AIOps Survey**（Salesforce Research）— 时间线重建、因果图/random walk、四级自动化成熟度。https://arxiv.org/pdf/2304.04661 ｜ 支撑 5 项
- **[5] RCACopilot** — LLM 驱动 on-call 系统（EuroSys 2024，微软真实事件）。https://arxiv.org/abs/2305.15778 ｜ 支撑 4 项
- **[8] 数字取证时间线 SoK** — 时序排序/关联、时间戳归一化、时区误差量级（FSI:DI，同行评审）。https://arxiv.org/abs/2504.18131 ｜ 支撑 5 项
- **[9] TAMO** — LLM-based RCA 三大障碍（亦见 IEEE Xplore 11229957）。https://arxiv.org/abs/2504.20462 ｜ 支撑 5 项
- **[10] LLM-TSFD** — 工业时序故障诊断，LLM 四角色 + 定制 prompt 结构（Expert Systems with Applications vol.264, 125861，同行评审）。https://www.sciencedirect.com/science/article/abs/pii/S0957417424027283 ｜ 支撑 2 项
- **[7] RC-LLM** — 残差式分层多源 telemetry 融合（CCF AIOps 2025 挑战赛投稿，⚠️ **非同行评审，仅引用方法**）。https://arxiv.org/abs/2602.08804 ｜ 支撑 4 项

**从业者 / 厂商实践来源**

- **[11] Google SRE** — *How Google SRE is using agentic AI to improve operations*（primary）。https://cloud.google.com/blog/products/devops-sre/how-google-sre-is-using-agentic-ai-to-improve-operations
- **[12] incident.io** — AI SRE agent 定义（blog）。https://incident.io/blog/ai-sre-agent-definition
- **[13] Datadog** — LLM Observability 文档（primary）。https://docs.datadoghq.com/llm_observability/
- **[14] Grafana** — LLM observability with OpenTelemetry（blog）。https://grafana.com/blog/a-complete-guide-to-llm-observability-with-opentelemetry-and-grafana-cloud/

**其他抓取来源（背景佐证，未单列编号）**

- TrueFoundry / CloudRaft / Augment / Elastic — LLM 工作流可观测性与 AI SRE 实践（blog）
- 知识图谱 / CBR / RAG-vs-finetune 深度：ACM `3746635`、Springer/Nature/PMC 多篇（primary）
- 信任校准 / 自动化等级：SAGE `10.1177/154193121005400425`、PMC `11573890`、Springer `s00146-025-02422-7`（primary）
- 幻觉与失败模式：insightfinder — *Hallucination & RCA LLM failure modes*（blog）

---

*报告由多智能体深度研究工作流生成：6 个检索角度 · 28 个来源 · 136 条声明 · 25 条经 3 票对抗式验证（25 确认 / 0 推翻）· 111 个 agent。所有结论可追溯到上述来源；争议处已在正文标注 ⚠️ Caveat。*
