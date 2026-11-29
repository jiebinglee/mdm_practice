# PostgreSQL 增量迁移约定（D-03）

本目录是业务表结构变更的唯一交付通道：手写 PostgreSQL 增量 SQL 脚本，并在 sys_schema_migration 台账登记。约定参照插件侧 plugins/*/migrations/postgresql/ 的数字前缀 SQL 脚本与 sys_plugin_migration 执行台账，不复用插件执行器或插件台账表。

## 命名与顺序

- 文件名为 NNN_动词_对象.sql，NNN 是三位数序号，例如 [001_create_migration_ledger.sql](001_create_migration_ledger.sql)。一个文件承载一次结构变更，后续脚本按序号递增追加。
- 只按文件名升序执行，不按修改时间、ORM 导入顺序或插件清单顺序执行。
- 已发布的脚本不得修改、删除或改名，只能追加新脚本；修复已发布变更也必须通过后续脚本交付。
- 仅支持 PostgreSQL，不提供其他数据库兼容分支。不新增 alembic 迁移，也不补 alembic/versions/。

## 事务与登记

每个脚本整体包在 BEGIN; ... COMMIT; 内，头部注释写明「目的 / 影响表 / 回滚 SQL」。结构变更与台账登记必须处于同一事务；不能在该事务中执行的操作须先提交专项方案，不自行绕过约定。

每个脚本结尾、COMMIT; 之前自行登记，首个台账脚本也登记自身：

```sql
INSERT INTO sys_schema_migration(filename, note)
VALUES ('<本文件名>', '<一句话说明>')
ON CONFLICT (filename) DO NOTHING;
```

台账字段为 filename（主键）、applied_at（TIMESTAMPTZ，默认 now()）、applied_by（VARCHAR(64)，默认 current_user）及 note（TEXT）。applied_by 自动记录数据库执行角色；如需记录真实执行人，执行时在登记语句中显式指定 applied_by，不改已发布脚本。

ON CONFLICT 只避免重复登记，不代表脚本的 DDL 可安全重复执行。IF NOT EXISTS 不校验已有表结构；执行前必须确认台账和实际结构一致，不能用它隐藏结构差异。

## 初始化与已有库升级

- 全量基线为 [sql/ruoyi-fastapi-pg.sql](../ruoyi-fastapi-pg.sql)，仅用于新库。它含 drop table，**禁止作为升级脚本重跑**。
- 已有库升级只执行本目录中尚未登记的增量脚本，不依赖启动时的 Base.metadata.create_all 补列；create_all 只补建缺失表，不修改已有表。
- 首次接入先执行 001_create_migration_ledger.sql，建立并登记台账；新库初始化已建台账表，仍通过该脚本登记自身，不把初始化脚本登记成增量迁移。
- ruoyi db 系列命令与 alembic 一并冻结，保留在底座中，不再使用（包括诊断命令），不改造 CLI 接入 SQL 迁移。本目录不提供自动执行器；执行与核验由获授权的数据库维护人员负责。

交付与执行流程：

1. 按 [AGENTS.md](../../../AGENTS.md#何时走-openspec) 先确认方案，明确目标环境、前置版本、备份、锁／停机风险、事务边界、影响表及回滚 SQL；不可逆操作说明备份恢复或前向修复方案。
2. 提交结构改动时同时提交增量脚本，确认文件名、事务与自身登记一致；先在专用库验证升级、失败回滚及重复执行策略，不直接在开发库或生产库试跑。
3. 执行前查询 sys_schema_migration，核对已登记文件与真实表结构；从未建台账的已有库先执行首个脚本，再只按文件名升序执行未登记脚本，不并行执行。
4. 任一脚本失败立即停止，确认事务回滚后再处理，不继续执行后续脚本；不能仅补写台账掩盖未完成的 DDL。
5. 执行后核对实际表结构与 sys_schema_migration 的 filename、applied_at、applied_by、note，留存执行记录；回退按脚本头部方案获确认后执行，并核对台账与实际结构，不自行删除历史登记或修改已发布脚本。

本次只交付约定与首个脚本，未执行数据库迁移；真实库升级、回滚与重复执行验证须在获授权的专用环境另行完成。