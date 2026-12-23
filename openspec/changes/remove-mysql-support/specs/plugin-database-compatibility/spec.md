# Spec Delta

## Purpose

规定插件清单如何声明数据库兼容性，以及插件按数据库方言组织的 migration、seed 脚本如何被校验和执行，保证插件只面向 PostgreSQL 宿主。

## ADDED Requirements

### Requirement: 插件数据库兼容声明仅允许 PostgreSQL
插件清单的 `compatibility.databases` SHALL 只接受 `postgresql`，且不得重复；声明其他数据库（包括 `mysql`）的清单 MUST 校验失败，错误指向 `compatibility.databases`。未声明该字段时视为不限制。

#### Scenario: 声明 postgresql 通过校验
- **WHEN** 插件清单声明 `compatibility.databases: [postgresql]` 或未声明该字段
- **THEN** 清单校验通过

#### Scenario: 声明 mysql 校验失败
- **WHEN** 插件清单的 `compatibility.databases` 包含 `mysql`
- **THEN** 清单校验失败，错误路径为 `compatibility.databases`

### Requirement: 拒绝 MySQL 方言脚本目录
插件的 `migrations/` 或 `seeds/` 下 SHALL NOT 出现 `mysql` 方言子目录，清单也不得登记此类路径；出现时插件扫描、构建与安装前校验 MUST 失败并指出违规路径，平台 MUST NOT 在 PostgreSQL 上执行这些脚本。

#### Scenario: 清单登记 MySQL migration 被拒绝
- **WHEN** 插件清单的 migrations 或 seeds 列表包含 `migrations/mysql/...` 或 `seeds/mysql/...`
- **THEN** 校验失败，错误信息给出该路径并提示仅支持 PostgreSQL

#### Scenario: 包内存在 MySQL 方言目录被拒绝
- **WHEN** 插件包目录中存在 `migrations/mysql/` 或 `seeds/mysql/` 目录（即使清单未登记）
- **THEN** 结构校验失败，脚本不会被执行

### Requirement: PostgreSQL 方言脚本按当前数据库执行
平台 SHALL 执行 `migrations/postgresql/`、`seeds/postgresql/` 下登记的脚本，以及不位于方言子目录、对所有宿主通用的已登记脚本。

#### Scenario: PostgreSQL 宿主安装插件
- **WHEN** 宿主数据库为 PostgreSQL，插件登记了 `migrations/postgresql/001_init.sql`
- **THEN** 安装时执行该脚本并记录执行结果

### Requirement: 随仓库提供的插件仅含 PostgreSQL 脚本
仓库自带插件（含示例插件与 AI 插件）SHALL 只包含 PostgreSQL migration 与 seed，并只声明 `postgresql` 兼容；AI 插件的会话存储 MUST 使用 PostgreSQL 存储引擎，不得回退到其他引擎。

#### Scenario: 自带插件通过严格校验
- **WHEN** 对仓库内每个插件执行清单与结构校验
- **THEN** 全部通过，且其中不存在 MySQL 方言脚本或声明

#### Scenario: AI 插件存储引擎
- **WHEN** AI 插件在 PostgreSQL 宿主上获取会话存储引擎
- **THEN** 返回 PostgreSQL 存储引擎，schema 为 `public`
