"""
回测台——项目唯一的客观信号，尽早建。

做法：从已验证案例库取历史 ticket，喂入症状 + 上下文，**盖住结论**，让在线诊断 agent 推，
再跟「已验证的真实动作 / 根因」对比，得出准确率。

用途：
- 量化 agent 表现，避免再次「效果一般却不知为什么」；
- 作为迭代故障传播图 / playbook 的依据。
"""
from __future__ import annotations


def run_backtest(*args, **kwargs):
    """在已验证案例集上回测诊断 agent，输出准确率等指标。TODO。"""
    raise NotImplementedError("待实现")
