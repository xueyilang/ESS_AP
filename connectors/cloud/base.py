"""
云平台连接器接口。

明天迁移的 cloud API 代码请实现这个 Protocol。覆盖项目说明里的数据源：
snapshot / system log（UTC）/ error log / 10s & 5min telemetry / 功率曲线 /
固件升级与操作指令记录。读取**保留原始响应**供归档。

时区提醒：system log / telemetry 的时间戳是 UTC，进入系统后统一走 data/timezone.py。
"""
from __future__ import annotations

from datetime import date, datetime
from typing import Protocol, runtime_checkable


@runtime_checkable
class CloudPlatformClient(Protocol):
    """ESS 云平台的只读接口（最小集，可按需扩展）。"""

    def get_snapshot(self, system_id: str) -> dict:
        """当前配置：EMS/BMS 版本、电池数、电表配置、拓扑 ..."""
        ...

    def get_system_log(self, system_id: str, start: datetime, end: datetime) -> list[dict]:
        """配置变更 / 固件升级记录（时间戳为 UTC）。"""
        ...

    def get_error_log(self, system_id: str, start: datetime, end: datetime) -> list[dict]:
        """error / warning / info 记录。"""
        ...

    def get_telemetry(
        self, system_id: str, start: datetime, end: datetime, resolution: str = "5min"
    ) -> list[dict]:
        """详细数据包。resolution: '10s' | '5min'。注意数据量，下游需先聚合成特征。"""
        ...

    def get_power_curve(self, system_id: str, day: date) -> dict:
        """某日功率曲线。"""
        ...

    def get_operation_commands(
        self, system_id: str, start: datetime, end: datetime
    ) -> list[dict]:
        """历史操作指令记录。"""
        ...
