---
description: "编写或审查 PostgreSQL SQL、表结构变更脚本、数据修复与菜单权限 SQL 时使用；表结构变更只走 sql/migrations 增量脚本。"
applyTo: "ruoyi-fastapi-backend/sql/**,ruoyi-fastapi-backend/alembic/**,ruoyi-fastapi-test/**/*.sql"
---

# PostgreSQL SQL 与数据变更规范

仅支持项目约定的 PostgreSQL。D-03 已定：业务表结构变更统一用手写增量 SQL 脚本，并在 `sys_schema_migration` 台账登记。权威约定是 [迁移约定 README](../../ruoyi-fastapi-backend/sql/migrations/README.md)；本文件是编写要点，与 README 或 [AGENTS.md](../../AGENTS.md) 冲突时以它们为准。

## 1. 入口与边界

- 表结构变更的唯一通道：`ruoyi-fastapi-backend/sql/migrations/` 下的手写增量脚本，结构改动与脚本同一次提交。
- 不新增 alembic 迁移，不补 `alembic/versions/`；`ruoyi db` 命令组连同诊断命令一律不运行；不新增迁移执行器。
- [完整 PostgreSQL 初始化 SQL](../../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql) 只用于新库，含 DROP TABLE，禁止当升级脚本重跑。
- ORM 的 `create_all` 只补建缺失的表，不修改已有表，不能替代迁移或回填。
- 区分用途并说明：空库初始化、存量库升级、菜单／种子数据、一次性修复、测试 SQL，不混用。
- MySQL 历史文件和分支不修改、不新增、不顺手清理。插件自带的 `migrations/` 与 `sys_plugin_migration` 只是约定参照，不当作主项目迁移。
- 结构变更先出方案并获确认（AGENTS.md「何时走 OpenSpec」），方案写明：目标环境、前置版本、备份、锁／停机风险、事务边界、影响表、回滚 SQL。

## 2. 脚本格式（据 README）

- 文件名 `NNN_动词_对象.sql`，NNN 是三位递增序号，如 `001_create_migration_ledger.sql`；一个文件承载一次结构变更。
- 只按文件名升序执行，不按修改时间或导入顺序。
- 已发布的脚本不得修改、删除、改名，只能追加新脚本；修复已发布的变更也通过后续脚本交付。
- 整个脚本包在 `BEGIN; … COMMIT;` 内，头部注释写明「目的 / 影响表 / 回滚 SQL」。
- 结构变更与台账登记必须在同一事务；不能在事务里执行的操作，先提交专项方案，不自行绕过。
- 台账登记写在 `COMMIT;` 之前：

```sql
BEGIN;
-- 目的：…
-- 影响表：…
-- 回滚 SQL：…

-- 结构变更（DDL）…

INSERT INTO sys_schema_migration(filename, note)
VALUES ('<本文件名>', '<一句话说明>')
ON CONFLICT (filename) DO NOTHING;
COMMIT;
```

- `ON CONFLICT` 只避免重复登记，不代表 DDL 可重复执行；`IF NOT EXISTS` 不校验已有结构。两者都不用来掩盖结构或数据差异，也不默认所有脚本都能重复执行。

## 3. 编写要点

- 表、列、约束、索引名用 snake_case，SQL 关键字大写，写明列名；避免 `SELECT *`，`INSERT` 不依赖隐含的列顺序。
- 业务表名用 `<业务名>_<实体>`，不用 `sys_` 前缀；与 DO 的表名、迁移脚本里的表名保持一致。
- 唯一、外键、非空、检查约束和删除策略按业务规则设计；业务唯一键必须有 UNIQUE 约束，不能只靠 service 校验。
- DO、VO、SQL 的类型、长度、默认值、可空性保持一致；约束变更先确认。
- 索引依据实际的查询、过滤、排序设计；不建没人用的索引。
- 时刻遵守 UTC 类型契约（DO 用 `DbUtcDateTime`），日期不机械改成时刻；枚举值与后端、字典一致。
- 参数值用绑定；动态标识符只来自可信映射，不拼接用户输入。
- `UPDATE` / `DELETE` 必须有明确的筛选条件和预期影响行数，执行前先用 `SELECT` 核对。
- 脚本里不放真实账号、密码、密钥。

## 4. 执行与回退

- 本目录不提供自动执行器；执行与核验由获授权的数据库维护人员负责。AI 不执行迁移，除非用户明确要求并指定专用库。
- 执行前查询 `sys_schema_migration`，核对已登记文件与真实表结构；只按文件名升序执行未登记的脚本，不并行。
- 任一脚本失败立即停止，确认事务回滚后再处理，不继续执行后续脚本；不能只补写台账来掩盖未完成的 DDL。
- 执行后核对表结构与台账的 filename、applied_at、applied_by、note，并留存执行记录。
- 先在专用库验证升级、失败回滚和重复执行策略，不在开发库或生产库直接试跑。
- 大表变更或回填要分批，并评估锁与时长；破坏性操作单独说明并确认。
- 可逆步骤写明回滚 SQL；不可逆的变更给出备份恢复或前向修复方案，不为了形式上可逆而删数据。
- 回退按脚本头部方案、获确认后执行，不自行删除历史登记或修改已发布脚本。
- 入口未验证或真实库未验证时如实标记，不声称迁移已交付。

## 5. 菜单、权限与字典 SQL

- 新增页面或接口要核对：菜单的 parent、path、component、按钮权限和角色授权；权限标识与后端、前端完全一致。
- 菜单 ID 不复制样板，不假定序列或 ID 空闲。
- 菜单、字典这类种子数据放在哪个文件，按 [架构地图第二部分](../../docs/architecture-map.md) 的步骤清单；清单没覆盖的先在方案里说明并等确认【待确认】。
