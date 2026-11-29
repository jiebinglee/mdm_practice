-- 目的：建立平台表结构迁移执行台账
-- 影响表：新增 sys_schema_migration
-- 回滚：DROP TABLE IF EXISTS sys_schema_migration;
BEGIN;

CREATE TABLE IF NOT EXISTS sys_schema_migration (
    filename    VARCHAR(255) PRIMARY KEY,
    applied_at  TIMESTAMPTZ  NOT NULL DEFAULT now(),
    applied_by  VARCHAR(64)  NOT NULL DEFAULT current_user,
    note        TEXT
);

COMMENT ON TABLE sys_schema_migration IS '平台表结构迁移执行台账';

INSERT INTO sys_schema_migration(filename, note)
VALUES ('001_create_migration_ledger.sql', '建立平台迁移台账表')
ON CONFLICT (filename) DO NOTHING;

COMMIT;