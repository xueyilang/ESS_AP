"""
案例库——已验证有效案例的可检索集合（在线诊断的「先例」来源）。

检索 = 症状向量 + 系统上下文结构化过滤（如同 EMS 版本 / 同拓扑）。
检索机制（向量 / 关键词 / SQL）是**可换索引**，不在此处锁定——底层语料是 contracts.Case，
索引方式以后可加可换（这正是「先不锁定 RAG」的底气）。
"""
from __future__ import annotations

from contracts.schemas import Case


def retrieve_similar(symptom: str, context: dict | None = None, top_k: int = 5) -> list[Case]:
    """检索与当前症状 / 上下文相似的历史案例。TODO：先实现简单过滤，后续可加向量检索。"""
    raise NotImplementedError("待实现")
