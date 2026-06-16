# ESS_ap

根据 CRM ticket，人机交互式处理储能系统（ESS）运行故障，并在云平台上修改系统设置，
达到客户 / 安装商想要的运行逻辑。初期面向德国市场。

> 当前为**框架阶段**：目录结构、契约骨架与各级文档已就位，多数模块为带说明的占位实现。
> 设计思路与架构决策见根目录 [`CLAUDE.md`](./CLAUDE.md)。

## 目录结构

```
ESS_ap/
├── CLAUDE.md            项目北极星：架构决策、数据捕获契约、模块地图、路线图
├── contracts/          冻结的跨模块契约（schema、动作空间）— 其他模块从这里 import
├── connectors/         对接外部系统的 API 客户端：CRM + 云平台
│   ├── crm/
│   └── cloud/
├── data/               时间对齐、事件时间线重建、特征聚合、案例存储
├── knowledge/          案例库、故障传播图、离线抽取 pipeline
├── agent/              在线诊断闭环、根因 → 三档动作映射
└── evaluation/         回测台
```

## 快速开始

```bash
# 1) 准备环境
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2) 配置密钥（不会进 git）
cp .env.example .env        # 然后编辑 .env 填入真实值

# 3) 从仓库根目录运行（保证 import 可解析）
python -c "import contracts.schemas, contracts.actions; print('contracts OK')"
```

## 明天要做的：迁移 API 代码

把另一个项目里的 CRM / 云平台 API 代码迁到 `connectors/` 下，
按 `connectors/crm/base.py`、`connectors/cloud/base.py` 里的接口约定实现。
详见 [`connectors/README_MIGRATION.md`](./connectors/README_MIGRATION.md)。

## 重要约定

- **数据与密钥不进 git**：原始数据 / 案例语料放数据库或云存储，密钥放 `.env`。
- **从仓库根目录运行**，模块间自由 `import`（现阶段「文件夹不是墙」）。
- 时区统一走 `data/timezone.py`（`Europe/Berlin`，正确处理冬夏令时）。
