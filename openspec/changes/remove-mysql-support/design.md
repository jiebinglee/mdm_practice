# Design

## Context

- 需求见 [proposal.md](proposal.md)，行为契约见 `specs/database-platform`、`specs/plugin-database-compatibility`。
- MySQL 支持以三种形态存在：①按 `db_type` 或 `dialect.name` 分支的代码（驱动适配、方言 insert、列类型、生成器类型映射、时间规则）；②独立的 MySQL 资产（Compose、Dockerfile、env 模板、nginx 配置、初始化 SQL、插件 MySQL 脚本）；③CI、脚本、测试和文档中对两种引擎的并列描述与参数化。
- 现有分支中有 SQLite 分支，供单元测试使用（如 `notice_dao`、`job_runtime_dao`、`release_dao`、`common/types.py`），本变更保持不变。
- PostgreSQL 现有行为是"else"分支：`role_do`、`notice_do` 在非 MySQL 时已使用 `SmallInteger`、`LargeBinary`，去掉条件后 PostgreSQL 的 ORM 类型不变，**不产生表结构变化**。
- 涉及底座（`config/`、`common/`、`utils/`、`plugins/core/`、`cli/`），按 AGENTS.md 需经本设计确认后才能改。

## Goals / Non-Goals

**Goals:**
- PostgreSQL 的运行时行为（连接参数、时区、ORM 类型、生成器输出、插件执行）与改动前逐项一致。
- 不支持的引擎在配置加载或插件校验阶段尽早失败，不出现运行期静默回退。
- 每个任务组可单独提交，每次提交后后端测试通过。

**Non-Goals:**
- 不抽象新的"方言适配层"，也不为将来接入其他数据库预留扩展点。
- 不调整 SQLite 测试基建，只删除 MySQL 兼容。

## Decisions

### D1 配置层用类型收窄拒绝 MySQL
`DataSourceSettings.db_type` 从 `Literal['mysql','postgresql']` 收窄为 `Literal['postgresql']`，由 Pydantic 产生指向字段的校验错误。保留字段本身（不删 `db_type`），现有 `.env` 文件无需改结构。
- 备选：保留 `mysql` 取值，在启动时报错 → 错误更晚出现，并保留无用分支，不采用。
- `sqlglot_parse_dialect` 固定返回 `postgres`；`_DATABASE_DRIVER_ADAPTERS`、`_SESSION_TIMEZONE_QUERY` 只保留 PostgreSQL 条目，保持字典结构以减少改动面。

### D2 代码分支"删 MySQL、留 PostgreSQL/SQLite"
- 方言 insert（`notice_dao`、`job_runtime_dao`、`release_dao`）删除 MySQL 分支和 `sqlalchemy.dialects.mysql` 导入，其余分支和"未知方言报错"逻辑不动。
- `DbUtcDateTime`：去掉 MySQL `DATETIME(fsp=3)` 分支，naive UTC 处理只对 SQLite 生效。
- `role_do`、`notice_do`：去掉按 `db_type` 的条件，直接使用 `SmallInteger`、`LargeBinary`。
- 生成器：`GenConstant` 中以 `'mysql'` 为键的类型映射整项删除；`gen_dao` 删除 MySQL 元数据适配器；`gen_util`、`time_util`、`template_util` 删除 MySQL 专属规则（TIME 时长确认、`fsp` 关键字等），PostgreSQL 路径原样保留。
- AI 插件：`_STORAGE_ENGINE_REGISTRY` 只保留 `postgresql`；未知类型改为抛出明确异常而非回退（配置层已拒绝非 PG，此处属于防御），`db_schema` 固定 `public`。

### D3 插件严格模式（已与用户确认）
- 清单：`CompatibilityManifest.databases` 收窄为 `list[Literal['postgresql']]`。
- 方言目录：只把 `mysql` 从 `DATABASE_DIALECT_DIRS` 删除是**不安全**的——`filter_current_database_paths` 会把 `migrations/mysql/*.sql` 当作通用脚本，在 PostgreSQL 上执行。因此在插件结构校验（`plugins/core/validation/structure.py`，扫描、构建、安装前都经过）中新增规则：`migrations/` 或 `seeds/` 的第一层子目录为不受支持的方言（`UNSUPPORTED_DATABASE_DIALECT_DIRS = {'mysql'}`）时报错，并同时检查清单登记路径与包内实际目录。`DATABASE_DIALECT_DIRS` 保留为 `{'postgresql'}`，执行过滤逻辑不变。
- 这组拒绝规则是仓库中**唯一有意保留**的 `mysql` 字面量（另有对应测试），验收检索时作为例外登记。
- 备选：宽松忽略 → 用户已否决。

### D4 先去代码依赖，再移除驱动
任务顺序：配置与连接 → 系统管理 → 代码生成器 → 插件平台与自带插件 → CLI 与脚本 → 依赖与部署资产 → 测试编排与 CI → 文档收尾；每组同时完成本组的测试与文档。依赖（`asyncmy`、`PyMySQL`）在代码和脚本中不再 import 后才移除；`requirements.txt` 改为与 `requirements-pg.txt` 相同内容（用户确认，合并留 T-19）。

### D5 测试处理原则
- 以 `mysql` 作为"任意合法配置"样例的测试（CLI、TUI 快照、配置、生成器服务等）改为 `postgresql`（端口 5432），断言随之调整。
- 只验证 MySQL 行为的用例（MySQL 驱动 URL、TINYINT 编译、MySQL TIME 确认、AI 插件 MySQL SQL 内容、harness 的 mysql 参数）删除；删除前在 tasks 中逐项列出对应的 PostgreSQL 用例，确认覆盖仍在。
- 依赖 MySQL 方言目录的插件生命周期测试（`test_migration`、`test_seed`、`test_script`）改写为：PostgreSQL 目录被执行、通用脚本被执行、`mysql` 目录被结构校验拒绝。
- `tests/module_identity/conftest.py` 中为 SQLite 编译 MySQL `TINYINT` 的钩子在 `role_do` 改用 `SmallInteger` 后删除，同时 `db_type` 改为 `postgresql`。
- 新增测试只覆盖新行为：`db_type=mysql` 被拒绝、清单声明 `mysql` 被拒绝、`migrations|seeds/mysql` 被拒绝。

### D6 CI 与脚本
- `ci-integration.yml` 删除 MySQL 服务、`--config mysql`、`--engine mysql`、网络冒烟 mysql 数据源，改为 PostgreSQL（网络冒烟需要真实数据源时改用已有 PG 服务）。
- `ci_plan.py` 矩阵引擎只保留 `postgresql`；`check_compose.py` 只检查 pg 两份 Compose；`.github/tests` 同步。
- `scripts/verify_timezone_database.py`、`plugin_release_integration.py` 的 `--engine/--config` 只接受 `postgresql`；`migrate_job_fields.py` 只保留 PostgreSQL 事务路径。
- GitHub Actions 是否在本仓库启用【待确认】，CI 文件改动只能通过 `.github/tests` 本地验证。

### D7 文档与生成产物
- 改写"现行支持"类描述；CHANGELOG 和 backlog 中的历史记录保持原样。
- `docs/codemap/dot/` 用 `generate.ps1` 重新生成，不手改；README 生成信息人工更新。

## Risks / Trade-offs

- [外部插件声明 mysql 后无法安装] → 用户已接受严格模式；在 `plugin_development.md` 中写明，错误信息直接给出违规路径与"仅支持 PostgreSQL"。
- [已有部署仍用 `DB_TYPE=mysql`/`.env.dockermy`] → 启动即报校验错误；本项目只有 PostgreSQL 部署【待确认】，无数据迁移需求。
- [删除 MySQL 用例造成覆盖缺口] → D5 逐项核对 PG 对应用例后才删。
- [CI 文件改动无法在本地完整运行] → 用 `.github/tests` 覆盖计划与 Compose 契约；完整 CI 是否通过视 Actions 是否启用而定，在报告中如实说明。
- [改动面大、跨底座] → 按任务组小步提交，每组提交前跑相关 pytest 和 `ruff check .`。

## Migration Plan

- 部署侧：仅 PostgreSQL 部署，无需迁移；`.env.*` 中 `db_type` 已为 `postgresql` 的环境无感知。
- 回滚：每个任务组单独提交，按提交 `git revert` 即可；无表结构变化，无需数据回滚。

## Open Questions

- 网络冒烟作业（`ci-integration.yml` 中 db_type=mysql 的 `DB_SOURCES`）是否需要连接真实数据库，读完该作业后在实现时确定为 PostgreSQL 等价配置；不影响 specs 和任务划分。
