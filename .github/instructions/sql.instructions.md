---
description: "编写或审查 PostgreSQL SQL、表结构、数据修复、菜单权限及迁移方案时使用；迁移方式未定前不得新增迁移文件。"
applyTo: "ruoyi-fastapi-backend/sql/**/*.sql,ruoyi-fastapi-backend/alembic/**,ruoyi-fastapi-test/**/*.sql"
---

# PostgreSQL SQL 与数据变更规范

仅支持项目约定的 PostgreSQL；本文件规定安全要求，**不代表 D-03 已选择 SQL 脚本或 Alembic**。表结构／迁移／业务规则变更先按 [AGENTS.md](../../AGENTS.md) 提交方案并获确认。

## 1. 入口与边界

- D-03【待确认】前不新增迁移文件／versions 或自行指定增量脚本命名、版本账本、执行器；后续须明确基线、目录、顺序、执行者、回滚流程。
- 区分空库初始化、存量库升级、菜单／种子数据、一次性修复和测试 SQL，说明用途，不混用。
- [完整 PostgreSQL 初始化 SQL](../../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql) 含 DROP TABLE，不当升级脚本重跑；ORM create_all 不替代迁移或回填。
- MySQL 历史文件／分支不修改、不新增、不顺手清理；插件自身 migration／seed 不能当主项目迁移决策。

## 2. 编写与完整性

- 表／列／约束／索引名 snake_case，SQL 关键字大写，明确列名，避免 SELECT * 和依赖隐含列顺序的 INSERT。
- 唯一、外键、非空、检查约束、删除策略按规则设计；DO／VO／SQL 类型、长度、默认值、可空性一致，约束变更先确认。
- 索引依据实际查询／过滤／排序设计；时刻遵守 UTC 类型契约，日期不机械改时刻，枚举值与后端／字典一致。
- 参数值绑定，动态标识符只用可信映射，不拼接用户输入；UPDATE／DELETE 明确筛选和预期行数，执行前 SELECT 核对。
- 菜单 ID 不复制样板，不假定序列／ID 空闲；核对 parent、path、component、按钮权限与角色授权，前后端标识一致。
- 说明重复执行预期；不用 IF NOT EXISTS／ON CONFLICT DO NOTHING 隐藏结构／数据错误，不默认所有迁移都能重复执行。

## 3. 执行与回退

- 方案写明目标环境、前置版本、备份、锁／停机风险、事务边界、影响行数和验收查询；DDL 能否在事务执行按实际语句确认，不一概包 BEGIN。
- 大表变更／回填分批并评估锁与时长，破坏性操作单独说明及确认，不在开发库／生产库直接试跑。
- 可逆步骤明确，不可逆变更给备份恢复／前向修复方案，不为形式可逆而删数据。
- 在专用库验证升级与异常／重复执行策略，核对数据、权限、DO 与接口；入口未定或真实库未验证时如实标记，不声称迁移已交付。