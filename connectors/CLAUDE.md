# connectors/ — 外部系统 API 客户端

对接两个外部系统：
- `crm/` — 安装商建 ticket 的 CRM 平台。
- `cloud/` — ESS 云平台（snapshot / 日志 / telemetry / 功率曲线 / 操作指令）。

> 命名：没叫 `platform` 是为避开 Python 标准库的同名模块。

## 关键约定

- **依赖接口，不依赖实现**：系统其余部分只 import `crm/base.py`、`cloud/base.py` 里的
  `Protocol`（`CRMClient` / `CloudPlatformClient`）。明天迁移的真实客户端实现这些 Protocol，
  即可即插即用。迁移指引见 `README_MIGRATION.md`。
- **保留原始响应**：每次读取都要能拿到原始 payload，供 `contracts.Case.raw_archive_ref`
  归档（不可逆捕获——平台数据是动态的，错过不可重建）。
- **时区**：system log / telemetry 时间戳是 **UTC**；不要在这一层做时区转换，
  统一交给 `data/timezone.py`。
- **telemetry 数据量**：`get_telemetry` 可能返回海量 10s 数据，**不要直接喂给 agent**，
  由 `data/features.py` 先聚合成特征。
