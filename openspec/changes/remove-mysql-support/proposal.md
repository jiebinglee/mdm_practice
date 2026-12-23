# Proposal

## Why

项目已定为仅支持 PostgreSQL（AGENTS.md「项目概述」、architecture-map D2），但从上游继承的 MySQL 支持仍遍布部署文件、依赖、底座代码、插件平台、CI、测试和文档，导致"仅 PostgreSQL"只是约定，系统实际行为并未体现。backlog D-02 已定在本变更中一次清理全部范围；这也是本仓库第一次完整走 OpenSpec 流程（backlog T-21）。

## What Changes

- **BREAKING** 数据源配置只接受 `db_type = postgresql`；`mysql` 及其他取值在加载配置时校验失败，不再静默回退。
- **BREAKING** 插件清单 `compatibility.databases` 只接受 `postgresql`；插件包中出现 `migrations/mysql/`、`seeds/mysql/` 目录或在清单中登记这些路径时，结构校验失败（严格模式，已与用户确认）。
- **BREAKING** 删除 `dockermy` 运行环境（CLI 默认环境列表、`.env.dockermy.example`、`docker-compose.my.yml`、`Dockerfile.my`、`nginx.dockermy.conf`、`ruoyi-fastapi-test/docker-compose.test.my.yml`）。
- 删除 MySQL 初始化脚本 `ruoyi-fastapi-backend/sql/ruoyi-fastapi.sql`，以及示例插件（`plugins/ai`、`plugins/examples/python/task_demo`）中的 MySQL migration/seed。
- 去掉底座与系统管理代码中的 MySQL 分支：驱动适配、会话时区查询、MySQL 方言 insert／类型、代码生成器元数据与类型映射、时间工具中的 MySQL 规则、AI 插件存储引擎回退（原默认回退到 MySQL）。SQLite 测试分支保持不变。
- 依赖：`requirements.txt` 去掉 `asyncmy`、`PyMySQL`，改为与 `requirements-pg.txt` 相同的 PostgreSQL 依赖（两个文件都保留，合并留给 backlog T-19）。顺序为先去掉代码依赖，再移除驱动。
- 脚本：`verify_timezone_database.py`、`plugin_release_integration.py`、`migrate_job_fields.py`、`ruoyi-fastapi-test/prepare_e2e_compose.py` 只保留 PostgreSQL 路径。
- CI：`ci-integration.yml`、`ci-e2e.yml`、`ci-backend.yml`、`.github/scripts/ci_plan.py`、`check_compose.py` 及其 `.github/tests` 去掉 MySQL 作业、矩阵和 Compose 检查。
- 测试：删除 MySQL 专用用例，原以 `mysql` 作为通用配置样例的测试改用 `postgresql`；删除前确认对应 PostgreSQL 覆盖仍在。
- 文档与指令：README、后端 docs、测试 README、`.github/instructions`、`.github/skills`、docs/ 下方法论与地图中的 MySQL 支持描述改为仅 PostgreSQL；Pyreverse 产物按规则重新生成。CHANGELOG 等历史记录不改。
- 收尾（并入 backlog T-25）：删除 AGENTS.md 中"OpenSpec 尚未启用"和"MySQL 残留暂不处理"两条过渡条款，更新 backlog D-02／T-21／T-25 状态。

**不做什么**

- 不改任何表结构，不新增 `sql/migrations/` 脚本（本变更不涉及 schema 变化）。
- 不合并 `requirements.txt` 与 `requirements-pg.txt`（T-19）。
- 不移除 SQLite 相关分支（单元测试依赖）。
- 不修改 `sql/migrations/` 下已发布脚本、`alembic/` 及 `ruoyi db` 命令组。
- 不重构与 MySQL 无关的代码；不改 CHANGELOG 中的历史条目。
- 不处理第三方/外部插件的迁移，假设当前没有在用的、只声明 MySQL 的外部插件【待确认】。

## Capabilities

### New Capabilities

- `database-platform`：宿主应用支持的数据库引擎、数据源配置校验与驱动连接行为（仅 PostgreSQL）。
- `plugin-database-compatibility`：插件清单的数据库兼容声明，以及按方言组织的 migration/seed 目录的校验与执行规则。

### Modified Capabilities

（无，`openspec/specs/` 目前为空。）

## Impact

- **底座**（经 OpenSpec 设计确认后修改）：`config/database.py`、`config/env.py`、`common/types.py`、`common/constant.py`、`utils/time_util.py`、`utils/gen_util.py`、`utils/template_util.py`、`plugins/core/manifest/schema.py`、`plugins/core/lifecycle/script.py`、`plugins/core/validation/structure.py`、`plugins/core/management/dao/release_dao.py`、`cli/metadata/option_specs.py`、`cli/runtime/plugin/scaffold/v2.py`、`config/scheduler/job_execution.py`（仅注释）。
- **系统管理**：`module_admin/dao/job_runtime_dao.py`、`module_admin/dao/notice_dao.py`、`module_admin/entity/do/notice_do.py`、`module_admin/entity/do/role_do.py`、`module_generator/dao/gen_dao.py`。
- **业务区插件**：`plugins/ai/`（plugin.yaml、utils/ai_util.py、MySQL SQL、README）、`plugins/examples/python/task_demo/`。
- **依赖**：移除 `asyncmy`、`PyMySQL`；不新增依赖。
- **部署**：删除 dockermy 全套；PostgreSQL 部署路径不变。
- **前端**：仅删除 `vue3/web/bin/nginx.dockermy.conf` 并调整 `tests/plugins/pluginProxy.test.js`；无页面变化。
- **CI／测试**：MySQL 作业和矩阵移除，CI 组合数减少；约 30 个后端测试文件、`.github/tests`、`ruoyi-fastapi-test` 调整。
- **兼容性影响**：使用 MySQL 的部署、`.env.dockermy`、声明 MySQL 的插件包在本变更后不可用，这是预期结果。
