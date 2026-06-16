"""
telemetry 特征聚合——绝不把 10s / 5min 原始数组喂给 agent，先压成可读特征。

例：
- "PV 功率自某日起为 0"
- "SOC 在某时刻卡在 100% 持续 N 小时"
- "电池电压在某时刻骤降到 X"

输出应是少量结构化特征 / 事件，供时间线重建与诊断使用，而非原始序列。
依赖：connectors.cloud（取 telemetry）、data.timezone（对齐）。
"""
from __future__ import annotations


def summarize_telemetry(*args, **kwargs):
    """把原始 telemetry 聚合成特征 / 异常事件。TODO：定义具体特征集后实现。"""
    raise NotImplementedError("待实现")
