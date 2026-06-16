# knowledge/ — 知识层（离线为主）

把历史变成可用知识。这条线大半是确定性 ETL + 受约束的 LLM 抽取，做一次、定期刷新。

## 文件

- `extraction.py` — 离线抽取 pipeline：历史 ticket → 已验证 `Case`。三步：固定 schema 抽取、
  用 system log 反推真实动作、用 error log 验证有效性。
- `case_base.py` — 案例库：已验证案例的可检索集合（在线诊断的先例来源）。
- `fault_graph.py` — 故障传播图：末端症状反向溯因找根因；从手搭骨架起步、数据校准。

## 约定

- 只把**已验证有效**的案例喂给在线诊断（`VerifiedOutcome.effective == True`）。
- 检索机制是可换索引，底层语料是 `contracts.Case`；先别锁定 RAG / 向量库。
- 抽取里的时间窗对齐务必走 `data.timezone`。
- 图先小后大：手搭骨架 → 数据补边 / 校准 → 人工审核纠偏。
