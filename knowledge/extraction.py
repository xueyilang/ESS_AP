"""
离线抽取 pipeline——把历史 ticket 变成已验证案例（批处理，非实时）。

关键三步：
1. **固定 schema 抽取**：LLM 在 contracts.Case 的硬框架里填空，填不出的字段标记给人工。
2. **用 system log 反推「真实动作」**：在 ticket 的 open→close 时间窗内找配置变更 diff，
   那才是真正的「采取的动作」，而不是信 ticket 文字描述。
3. **用 error log 验证有效性**：变更后那个错误是否复发 → 写入 VerifiedOutcome.effective。

时区：时间窗对齐务必走 data.timezone（ticket 本地 vs log UTC）。
"""
from __future__ import annotations

from contracts.schemas import Case


def extract_case(ticket_id: str) -> Case:
    """从一条历史 ticket 抽取出结构化、已验证的 Case。TODO。"""
    raise NotImplementedError("待实现")
