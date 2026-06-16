"""
案例存储——项目唯一持久核心资产的读写接口。

要点（见根 CLAUDE.md「数据捕获契约」）：
- 存「原始 + 结构化」两层：结构化用 contracts.Case；原始归档单独存，
  由 Case.raw_archive_ref 指过去。
- 实际数据放在 **git 之外**（见 .gitignore 的 var/），路径由环境变量 CASE_STORE_PATH 配置。
- 这一层是日后检索（RAG / 图 / SQL）的可换索引的下游基础，接口要**架构无关**。
"""
from __future__ import annotations

from contracts.schemas import Case


def save_case(case: Case) -> str:
    """落库一条已处理案例，返回其存储引用。TODO：先用本地文件，后续可换数据库。"""
    raise NotImplementedError("待实现")


def load_case(ticket_id: str) -> Case:
    """按 ticket_id 读回案例。TODO。"""
    raise NotImplementedError("待实现")
