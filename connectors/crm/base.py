"""
CRM 连接器接口。

明天迁移的 CRM API 代码请实现这个 Protocol，系统其余部分只依赖该接口（而非具体客户端）。
所有读取都应**同时保留原始响应**，供案例归档（不可逆捕获，见根 CLAUDE.md）。
"""
from __future__ import annotations

from datetime import datetime
from typing import Protocol, runtime_checkable


@runtime_checkable
class CRMClient(Protocol):
    """安装商 ticket 系统的只读接口（最小集，可按需扩展）。"""

    def list_tickets(
        self, since: datetime | None = None, until: datetime | None = None
    ) -> list[dict]:
        """列出时间窗内的 ticket（返回原始 dict，字段映射在上层做）。"""
        ...

    def get_ticket(self, ticket_id: str) -> dict:
        """取单个 ticket 的完整原始内容（含开/关时间、对话、状态等）。"""
        ...
