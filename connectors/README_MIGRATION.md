# 迁移指引：把 CRM / 云平台 API 代码迁到这里

> 给「明天」的你：从另一个项目迁移 API 代码时照这个走。

## 放哪

- CRM 相关代码 → `connectors/crm/`
- 云平台相关代码 → `connectors/cloud/`

每个客户端实现对应的 `Protocol` 接口（见 `crm/base.py`、`cloud/base.py`），
这样系统其余部分无需改动就能用上真实实现。

## 步骤

1. 把旧项目的客户端文件拷进对应目录（如 `connectors/crm/client.py`）。
2. 让客户端类实现 `base.py` 里的方法签名。缺的方法先留 `raise NotImplementedError`，
   多出来的方法保留无妨。
3. 密钥**不要硬编码**：从环境变量读（见根目录 `.env.example` 的
   `CRM_API_*` / `CLOUD_API_*`）。例如：
   ```python
   import os
   base_url = os.environ["CLOUD_API_BASE_URL"]
   api_key = os.environ["CLOUD_API_KEY"]
   ```
4. **保留原始响应**：读取方法在返回结构化结果的同时，要能拿到原始 payload，
   供案例归档（见根 CLAUDE.md「数据捕获契约」）。
5. 迁移后跑一下连通性自测（先只读、别写）。

## 接口清单（最小集，可扩展）

`CRMClient`：`list_tickets(since, until)`、`get_ticket(ticket_id)`

`CloudPlatformClient`：`get_snapshot`、`get_system_log`、`get_error_log`、
`get_telemetry`、`get_power_curve`、`get_operation_commands`

## 注意

- 时区转换**不在这一层做**，统一交给 `data/timezone.py`（system log / telemetry 是 UTC）。
- `get_telemetry` 可能返回海量数据，调用方应限定时间窗，并由 `data/features.py` 聚合。
