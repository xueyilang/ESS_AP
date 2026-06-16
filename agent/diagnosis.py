"""
在线诊断 agent——假设驱动循环（实时，人在环）。

循环：
1. 接诊 / 路由：归一化 ticket，先分流「故障 vs 意图」两类（诊断逻辑不同）。
2. 提假设：检索案例库（先例）+ 故障传播图，给候选根因带先验。
3. 取证：对每个假设，调只读工具取**最能区分假设**的证据（错误码 / 配置 / 聚合特征），
   一次取一条，避免无脑全量拉。
4. 收敛：更新置信度，锁定根因或证据不足 / 冲突 → 转人工。

输出：问题清单 list[Finding]（多故障 / 多意图：拆解 → 并行诊断 → 对账 → 排序）。

架构（1 层 / 2 层 agent、要不要 LangGraph）**暂不锁定**——先把单故障闭环跑通再定。
"""
from __future__ import annotations

from contracts.schemas import Finding


def diagnose(ticket_id: str) -> list[Finding]:
    """对一条 ticket 产出问题清单（不含写操作；动作建议由 resolution 层补）。TODO。"""
    raise NotImplementedError("待实现")
