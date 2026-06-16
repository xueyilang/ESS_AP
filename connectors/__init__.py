"""对接外部系统的 API 客户端层：CRM + 云平台。

（没命名为 `platform` 是为避开 Python 标准库的同名模块 `platform`。）
系统其余部分只依赖 `crm/base.py`、`cloud/base.py` 里的接口，不依赖具体实现。
"""
