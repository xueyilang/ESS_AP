# data/ — 数据层（地基，关键路径）

把原始平台数据变成诊断能用的形态。路线图里这一层最先做、且必须做对。

## 文件

- `timezone.py` — **命门**。德国本地 ↔ UTC 换算，正确处理冬夏令时。所有时间统一走这里。
- `timeline.py` — 事件时间线重建：多源数据按时间窗合并成 UTC 排序的 `TimelineEvent` 列表。
  这是诊断的基本对象。
- `features.py` — telemetry 特征聚合：把 10s/5min 原始数据压成少量特征，**绝不把原始数组喂 agent**。
- `store.py` — 案例存储：`contracts.Case` 的读写（原始 + 结构化两层，数据在 git 之外）。

## 约定

- 先实现 `timezone.py` 并写夏令时测试用例——它错了，下游全错。
- `timeline.py` / `features.py` 依赖 `connectors` 取数、依赖 `timezone` 对齐。
- 存储数据放 `CASE_STORE_PATH`（默认 `./var/case_store`，已被 .gitignore 忽略）。
