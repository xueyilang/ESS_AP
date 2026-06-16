# contracts/ — 冻结的跨模块契约

这里定义整个项目共享的数据结构。**离线挖掘和在线诊断都依赖它们**，所以这是
路线图里「地基」阶段要冻结的东西。其他模块一律 `import`，不要复制定义。

## 文件

- `schemas.py` — 核心数据结构：
  - `Case`：**项目唯一的持久核心资产**。一条结构化的已处理案例，含原始归档指针、
    时间线、问题清单、人的决策、验证结果、版本来源。
  - `TimelineEvent`：事件时间线上的一个事件（诊断的基本对象）。
  - `Finding`：问题清单中的一项（一个 ticket 可多项）。
  - `Evidence` / `Hypothesis` / `SystemContext` / `HumanDecision` / `VerifiedOutcome` ...
- `actions.py` — 处理动作空间：`ResolutionTier`（三档，按严重性递进）、`RecommendedAction`。

## 约定

- **改动要谨慎**：契约一变，上下游都受影响。优先「加字段」而非「改 / 删字段」。
- **不可逆捕获**：`Case` 必须能容纳「原始 + 结构化 + 人的决策 + 验证」四样（见根 CLAUDE.md）。
  schema 可演进，但永远保留 `raw_archive_ref` 指向原始数据。
- **时区**：所有时间戳字段以 UTC 为规范（`ts_utc`），本地时间仅供阅读。
- 依赖方向：`schemas.py` 可 import `actions.py`；`actions.py` **不**反向依赖，避免循环。
