"""
故障传播图——节点是状态 / 事件，边是「经过时间会引发」。

诊断时由末端症状**反向溯因（abduction）**找根因；一个级联的根可能是下一层的症状，
需递归再诊一层（例：断开 ← 过放 ← SOC 触底 ← PV=0；而 PV=0 又分配置 / 硬件 / 天气）。

来源：由 agent 从历史案例学习，但**从工程师手搭的小骨架起步**，用 error log 的有效性
校准边权；人工审核纠偏。注意纯历史学出的图会偏向「被记录到的东西」，验证 + 审核用于纠偏。
"""
from __future__ import annotations

from contracts.schemas import Hypothesis, TimelineEvent


def abduce_root_causes(timeline: list[TimelineEvent]) -> list[Hypothesis]:
    """给定时间线上的观测事件，返回能解释级联的候选根节点（带先验）。TODO。"""
    raise NotImplementedError("待实现")
