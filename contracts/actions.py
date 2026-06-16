"""
契约：处理动作空间（三档，按严重性层层递进）。

设计要点（见根 CLAUDE.md）：
- 我们能处理的方式是有限且确定的，所以「给建议」主要是把根因分级映射到这三档，
  而不是让模型自由发挥。
- 原则：最小充分干预——能线上修就不派现场，能现场修就不换硬件。
- 档位同时决定人工介入强度。

本模块不依赖 schemas，避免循环引用。
"""
from __future__ import annotations

from enum import IntEnum

from pydantic import BaseModel, Field


class ResolutionTier(IntEnum):
    """三档处理方式。数值越大越严重 / 越不可逆，便于比较「哪个更轻」。"""

    ONLINE_CONFIG = 1        # 线上平台操作（改配置 / 远程复位）——最轻：agent 建议 → 人确认 → 写入
    ONSITE_INSTALLER = 2     # 需安装商现场处理——生成派工单 + 诊断
    HARDWARE_REPLACEMENT = 3  # 换硬件——生成 RMA 建议


class ParameterChange(BaseModel):
    """一次线上配置变更（仅 ONLINE_CONFIG 用）。写操作必须落在白名单 + 范围校验内。"""

    parameter: str
    old_value: str | None = None
    new_value: str | None = None
    unit: str | None = None


class RecommendedAction(BaseModel):
    """
    建议动作。诊断层确诊根因后，处理层把它映射成这里的一个动作。

    注意：agent 只产出**建议**，不直接写入；写入要过人工闸门 + 参数白名单 / 范围校验。
    """

    tier: ResolutionTier
    description: str = Field(..., description="一句话说清要做什么")
    parameter_changes: list[ParameterChange] = Field(
        default_factory=list, description="仅 ONLINE_CONFIG：拟改的参数（旧值 → 新值）"
    )
    expected_outcome: str = Field("", description="预期效果（用于事后验证）")
    rollback: str = Field("", description="回滚方案")
    requires_human_approval: bool = True
