"""
处理层——把确诊根因映射到三档动作空间（contracts.actions）。

与诊断层分离。因为动作空间有限且固定，这里主要是**分级映射 + 填动作模板**，
不是自由推理。原则：
- 最小充分干预（能线上修就不派现场，能现场修就不换硬件）；
- 置信度低则抬档转人工；
- 只产出建议，写入要过人工闸门 + 参数白名单 / 范围校验。
"""
from __future__ import annotations

from contracts.actions import RecommendedAction
from contracts.schemas import Finding


def recommend_action(finding: Finding) -> RecommendedAction:
    """根据确诊根因给出最小充分的建议动作。TODO。"""
    raise NotImplementedError("待实现")
