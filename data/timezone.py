"""
时区对齐工具——项目的「命门」。

system log / telemetry 记录为 UTC；CRM ticket 与人看的时间是德国本地（CET/CEST）。
跨源做时间窗 join 和事件排序时，必须统一到 UTC；错一小时（尤其冬夏令时切换那两天）
会导致因果顺序错乱、溯因与 join 全错。

冬夏令时（欧盟规则）：
- 夏令时开始：3 月最后一个周日 01:00 UTC，本地 02:00 → 03:00（CET→CEST，UTC+1→UTC+2）
- 夏令时结束：10 月最后一个周日 01:00 UTC，本地 03:00 → 02:00（CEST→CET，UTC+2→UTC+1）

实现要求：
- 用标准库 zoneinfo 的 'Europe/Berlin'（Windows 需安装 tzdata，见 requirements）。
- **不要手写固定 +1/+2 偏移。**
- 妥善处理 10 月「重复的小时」（本地 02:30 出现两次）的歧义。

必写测试用例（落到未来的 tests/ 或 evaluation/）：
- 3 月最后周日切换前后各一个时间戳，往返换算一致；
- 10 月最后周日「重复小时」的歧义处理；
- 普通冬季 / 夏季各一个时间戳。
"""
from __future__ import annotations

from datetime import datetime

BERLIN_TZ = "Europe/Berlin"


def local_to_utc(local_dt: datetime) -> datetime:
    """德国本地时间 → UTC。TODO：用 zoneinfo 实现，正确处理 DST 与重复小时。"""
    raise NotImplementedError("待实现：见模块 docstring 的 DST 规则与测试用例")


def utc_to_local(utc_dt: datetime) -> datetime:
    """UTC → 德国本地时间。TODO：同上。"""
    raise NotImplementedError("待实现：见模块 docstring 的 DST 规则与测试用例")
