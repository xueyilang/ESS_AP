"""
事件时间线重建——把一个时间窗内的多源数据合并成一条按时间排序的事件线。

这是诊断的基本对象（不是当前快照），用于处理偶发 / 级联故障：处理 ticket 时看到的常是
级联末端，需在时间线上反向溯因找根因。

输入：多个数据源（见 connectors）在 [start_utc, end_utc] 窗口内的记录。
输出：list[TimelineEvent]，已对齐到 UTC 排序。
依赖：data.timezone 做对齐。
"""
from __future__ import annotations

from datetime import datetime

from contracts.schemas import TimelineEvent


def reconstruct_timeline(
    ticket_id: str, start_utc: datetime, end_utc: datetime
) -> list[TimelineEvent]:
    """重建某 ticket 时间窗内的事件时间线。TODO：实现多源合并 + UTC 对齐排序。"""
    raise NotImplementedError("待实现")
