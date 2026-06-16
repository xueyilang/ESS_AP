"""
契约：核心数据结构（冻结后跨模块共享，改动需谨慎）。

这些 schema 是整个项目的「普通话」——离线挖掘与在线诊断都依赖它们。
设计原则见根 CLAUDE.md：
- 案例记录（Case）是项目唯一的持久核心资产，要捕获到「架构无关」。
- 原始 + 结构化两层都存；schema 可演进，留原始当保险。
- 诊断的基本对象是「重建出来的事件时间线」，不是当前快照。
"""
from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field

from .actions import RecommendedAction


class DataSource(str, Enum):
    """系统数据的来源类别（对应平台提供的各类数据）。"""

    CRM_TICKET = "crm_ticket"
    SNAPSHOT = "snapshot"            # 当前配置：EMS/BMS 版本、电池数、电表配置 ...
    SYSTEM_LOG = "system_log"        # 配置变更 / 固件升级（注意：记录为 UTC）
    ERROR_LOG = "error_log"          # error / warning / info
    TELEMETRY_10S = "telemetry_10s"
    TELEMETRY_5MIN = "telemetry_5min"
    POWER_CURVE = "power_curve"      # 每日功率曲线
    OPERATION_CMD = "operation_cmd"  # 历史操作指令记录


class TemporalStatus(str, Enum):
    """一个故障 / 发现在处理当下的时间态（对应「偶发 / 已自愈」问题）。"""

    ACTIVE = "active"                # 仍在发生
    RECURRING = "recurring"          # 反复出现
    SELF_RESOLVED = "self_resolved"  # 处理时已不存在（可能只需监控 / 向安装商解释）


class Severity(str, Enum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TimelineEvent(BaseModel):
    """
    重建事件时间线上的一个事件。时间线是诊断的基本对象。

    时区命门：`ts_utc` 是规范存储（所有源对齐到 UTC 排序）；`ts_local` 是德国本地时间，
    仅供人阅读。两者由 data/timezone.py 统一换算，必须正确处理冬夏令时切换，
    否则跨源因果顺序会乱。
    """

    ts_utc: datetime = Field(..., description="UTC 时间戳（排序 / 对齐的唯一依据）")
    ts_local: datetime | None = Field(None, description="德国本地时间（仅供阅读）")
    source: DataSource
    event_type: str = Field(..., description="如 'config_change' / 'error_E123' / 'pv_zero'")
    summary: str = Field(..., description="人类可读的一句话")
    payload: dict = Field(default_factory=dict, description="结构化细节（如参数旧值 → 新值）")


class Evidence(BaseModel):
    """支撑某个结论的证据指针——指回原始数据，让人能快速复核。"""

    source: DataSource
    locator: str = Field(..., description="定位原始数据的指针（log 行号 / 时间窗 / 文件引用）")
    summary: str = Field(..., description="这条证据说明了什么")


class Hypothesis(BaseModel):
    """诊断循环中的一个候选根因。"""

    root_cause: str
    prior: float = Field(..., ge=0, le=1, description="先验可能性（来自案例库检索 / 传播图）")
    confidence: float = Field(0.0, ge=0, le=1, description="取证后的当前置信度")
    supporting: list[Evidence] = Field(default_factory=list)
    refuting: list[Evidence] = Field(default_factory=list)


class Finding(BaseModel):
    """
    问题清单中的一项。一个 ticket 可能有多项（多故障 / 多意图）。
    诊断层（root_cause + evidence）与处理层（recommended_action）分离。
    """

    root_cause: str
    evidence: list[Evidence] = Field(default_factory=list)
    temporal_status: TemporalStatus
    severity: Severity
    recommended_action: RecommendedAction | None = None
    confidence: float = Field(0.0, ge=0, le=1)
    notes: str = ""


class SystemContext(BaseModel):
    """处理 ticket 当下的系统上下文（主要取自 snapshot）。"""

    ems_version: str | None = None
    bms_version: str | None = None
    battery_count: int | None = None
    meter_config: dict = Field(default_factory=dict)
    topology: str | None = None
    extra: dict = Field(default_factory=dict)


class Provenance(BaseModel):
    """版本 / 来源，便于日后筛选与重训。"""

    firmware_versions: dict = Field(default_factory=dict)
    agent_version: str | None = None
    fault_graph_version: str | None = None
    processed_at_utc: datetime | None = None


class HumanDecision(BaseModel):
    """
    人在环里的决策记录——最容易丢、却最值钱的训练标签。
    记录人对 agent 建议改了什么、为什么。
    """

    approved: bool
    edited_action: RecommendedAction | None = None
    rationale: str = ""
    operator: str | None = None


class VerifiedOutcome(BaseModel):
    """动作执行后的验证结果（从 error log 看故障是否复发）。"""

    error_recurred: bool | None = None
    checked_after_hours: float | None = None
    effective: bool | None = Field(None, description="是否确认有效（进案例库的关键标签）")
    notes: str = ""


class Case(BaseModel):
    """
    项目唯一的持久核心资产：一条结构化的已处理案例。
    （症状 + 上下文 → 动作 → 已验证结果），由时间窗 join 多个数据源拼出。

    不可逆捕获：除结构化字段外，必须保留 `raw_archive_ref` 指向当下归档的原始数据——
    平台数据是动态的（会被清 / 滚动），错过就无法重建时间线。
    """

    ticket_id: str
    symptom: str = Field(..., description="归一化后的症状（尽量用受控词表 / 错误码）")
    system_context: SystemContext = Field(default_factory=SystemContext)
    timeline: list[TimelineEvent] = Field(default_factory=list)
    hypotheses: list[Hypothesis] = Field(default_factory=list)
    findings: list[Finding] = Field(default_factory=list, description="问题清单")
    human_decision: HumanDecision | None = None
    verified_outcome: VerifiedOutcome | None = None
    provenance: Provenance = Field(default_factory=Provenance)
    raw_archive_ref: str | None = Field(
        None, description="指向 git 之外存储的原始输入归档（不可逆捕获的保险）"
    )
