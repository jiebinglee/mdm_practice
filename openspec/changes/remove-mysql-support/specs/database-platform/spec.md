# Spec Delta

## Purpose

规定宿主应用（Web 与 Job Worker）支持的数据库引擎及数据源配置、连接行为：项目只以 PostgreSQL 为运行目标，其他引擎在配置阶段即被拒绝。

## ADDED Requirements

### Requirement: 数据源仅接受 PostgreSQL
系统 SHALL 只接受 `db_type` 为 `postgresql` 的数据源配置；任一数据源声明其他取值（包括 `mysql`）时，配置加载 MUST 失败并给出指明 `db_type` 字段的校验错误，不得静默回退到其他引擎。

#### Scenario: PostgreSQL 数据源正常加载
- **WHEN** `DB_SOURCES` 中所有数据源的 `db_type` 均为 `postgresql`
- **THEN** 配置加载成功，Web 与 Worker 可使用这些数据源启动

#### Scenario: MySQL 数据源被拒绝
- **WHEN** 任一数据源的 `db_type` 为 `mysql`
- **THEN** 配置加载失败，错误信息指向该数据源的 `db_type` 字段

### Requirement: PostgreSQL 连接固定 UTC 会话时区
系统 SHALL 以 PostgreSQL 异步与同步驱动建立连接，并在连接参数中把会话时区固定为 UTC；启动健康检查 MUST 用 PostgreSQL 的时区查询确认会话时区为 UTC。

#### Scenario: 连接后会话时区为 UTC
- **WHEN** 应用使用合法的 PostgreSQL 数据源建立异步或同步连接
- **THEN** 该连接的会话时区为 UTC，健康检查通过

### Requirement: 不提供 MySQL 运行环境与依赖
仓库 SHALL NOT 提供 MySQL 专用的运行环境、部署编排、初始化脚本或数据库驱动依赖；CLI 可选环境 MUST 不包含 `dockermy`。

#### Scenario: CLI 不再识别 dockermy 环境
- **WHEN** 用户查看 CLI 默认环境列表
- **THEN** 列表中没有 `dockermy`，且仓库不提供 `.env.dockermy` 模板

#### Scenario: 安装后端依赖不引入 MySQL 驱动
- **WHEN** 用户按任一后端 requirements 文件安装依赖
- **THEN** 安装结果包含 PostgreSQL 驱动，不包含 asyncmy 或 PyMySQL

### Requirement: 代码生成器只读取 PostgreSQL 元数据
代码生成器 SHALL 只针对 PostgreSQL 数据源读取表与列元数据并映射字段类型；生成结果中的时间列 MUST 使用 PostgreSQL 带时区时间戳语义。

#### Scenario: 从 PostgreSQL 导入表
- **WHEN** 用户在代码生成器中从 PostgreSQL 数据源导入业务表
- **THEN** 表、列及字段类型按 PostgreSQL 规则映射，生成代码可在 PostgreSQL 上运行
