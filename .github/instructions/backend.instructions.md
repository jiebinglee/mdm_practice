---
description: "编写或修改后端 Python、FastAPI 接口、服务、DAO、ORM、VO 与业务定时任务时使用。"
applyTo: "ruoyi-fastapi-backend/**/*.py"
---

# 后端（FastAPI）编码规范

约束新增和本次修改的代码，不授权全库重构。目录权限、方案确认和命令以 [AGENTS.md](../../AGENTS.md) 为准；复用入口见 [架构地图](../../docs/architecture-map.md)。测试另遵守 [测试规范](testing.instructions.md)，SQL 另遵守 [SQL 规范](sql.instructions.md)。

## 1. 分层结构（严格遵守）

新业务模块放在后端根目录的 `module_<业务名>/`，不要默认放进系统管理模块；沿用四层结构：

```
module_xxx/
├─ controller/   # 路由层：只接收参数、校验权限、调用 service、返回响应
├─ service/      # 业务逻辑层：事务内的业务处理，调用 dao
├─ dao/          # 数据访问层：只写数据库查询，不写业务判断
└─ entity/
   ├─ do/        # SQLAlchemy 数据库模型（表结构）
   └─ vo/        # Pydantic 模型：请求参数、响应、分页查询
```

- controller 不写业务逻辑，不直接操作数据库；dao 不处理业务规则。
- 业务调用链为 controller → service → dao → DO，VO 可被相关层使用；禁止 controller 直接调用 DAO／数据库、DAO 反向调用 service、跨模块调用对方 controller。
- 跨模块先查公开服务／扩展契约；现有系统管理能力属于二次开发可复用的平台底座，修改权限仍按 AGENTS.md 执行。**新增代码**不得新增底座反向依赖业务的关系（含修改已有文件时新增的依赖）；D-01 的[已知宿主/装配依赖例外](../../docs/architecture-map.md#已知宿主装配依赖例外d-01)只允许保留，不自行复制、扩大或重划边界，确需新增例外先给书面方案并获确认。

## 2. 接口编写

- 路由与分层参照 [岗位控制器](../../ruoyi-fastapi-backend/module_admin/controller/post_controller.py)、[岗位服务](../../ruoyi-fastapi-backend/module_admin/service/post_service.py)、[岗位 DAO](../../ruoyi-fastapi-backend/module_admin/dao/post_dao.py)，复用 `APIRouterPro`、登录／权限／数据库会话依赖。
- 样板不是完整验收标准：日期范围过滤、并发唯一性和测试按需求落实，不照搬缺口；生成器产物也须审查。
- 每个接口必须声明权限标识，格式 `模块:功能:操作`，如 `system:post:list`、`system:post:add`。
- 增删改接口必须记录操作日志（使用项目已有的日志装饰器）。
- 返回统一使用项目封装的响应工具类，不要直接返回裸 dict 或 ORM 对象。
- 查询列表接口必须支持分页，使用项目已有的分页查询模型与工具。
- 涉及部门/用户范围的查询必须应用数据权限，不得绕过。
- URL 小写、用名词，沿用现有风格，例如 `/system/post/list`。
- OAuth/OIDC、登录等协议／公开端点遵守已有专用认证与响应契约，不机械套后台 RBAC／统一 JSON；新增例外先说明并获确认。
- 导出／下载沿用现有表单与流式响应契约；数据权限条件须由 DAO 实际应用，前端按钮隐藏不替代后端鉴权。

## 3. 数据库与模型

- 全部使用 SQLAlchemy 异步会话（`AsyncSession`），数据库操作要 `await`；禁止在 `async` 函数中调用同步阻塞数据库/网络操作。
- 禁止拼接 SQL 字符串，使用 ORM 表达式或参数化查询。
- 动态排序字段、表名等标识符来自可信映射／允许列表；会话不跨请求、并发任务或进程共享。
- 审计时间复用 `AuditTimeMixin`，操作者取当前用户；备注、软删除等按业务决定，不要求每张表包含同一组字段。编辑显式限制可写字段。
- service 管理事务，DAO 可 flush 但不自行 commit；多步写入原子提交，异常回滚。使用已有事务上下文的服务不重复提交调用方事务，外部通知在提交后执行。
- 仅以 PostgreSQL 为目标；MySQL 历史实现不新增、不恢复、不顺手清理。
- 表结构方式 D-03【待确认】，未定前不得新增迁移文件。完整初始化 SQL 不用于存量库升级，`create_all` 不替代增量迁移；菜单权限交付遵守同一确认边界。
- 并发唯一性不能只靠“先查再写”，约束／锁／冲突处理先设计，涉及表结构先确认。

## 4. VO（Pydantic）规范

- 请求、响应字段命名遵循现有 VO：Python 内部 snake_case，对外 JSON 使用项目已配置的驼峰别名机制，不要自己另搞一套。
- 字段加校验（长度、格式、必填），使用项目已有的校验装饰器/约定。
- 最低 Python 3.10；允许 `list[T]`、`dict[K, V]`、`T | None`，修改已有文件保持相邻风格，不做无关类型语法替换。
- 公共函数标注参数／返回类型，不用 Any 掩盖未知类型；Pydantic／SQLAlchemy 运行时类型不随意移入 TYPE_CHECKING。
- 校验接入实际端点并配反例测试，查询 VO 字段须落实 DAO 过滤或说明不支持。
- 时刻复用 `ApiUtcDateTime`、`DbUtcDateTime`、`TimezoneUtil`，遵守 UTC 存储／传输和展示时区契约；日期、时间段不一概当作时刻。

## 5. 代码风格

- 风格以 [Ruff 配置](../../ruoyi-fastapi-backend/ruff.toml) 为准：4 空格、行宽目标 120、单引号。只格式化本次文件，不全库自动修复或 unsafe-fixes。
- 命名：文件/函数/变量 snake_case，类 PascalCase，常量全大写下划线。
- 公共函数加类型注解；复杂函数写 docstring 说明参数、返回值、异常。
- 导入顺序：标准库 → 第三方 → 本项目。禁止 `from x import *`。
- 运行日志使用项目 logger／脱敏能力，不用 `print` 替代日志；不输出密钥、Token 或完整个人资料。CLI 标准输出遵守既有输出契约，不机械禁止。

## 5.1 异常处理

- 业务错误抛出项目已有的自定义异常（如服务异常、权限异常），由全局异常处理器转换为统一响应。
- 禁止裸 `except:` 和吞异常；捕获具体异常，必要时 `raise ... from e`。
- 宽泛捕获仅用于回滚／清理边界，必须重新抛出或明确转换，不把错误转成“成功／空列表”。

## 6. 安全

- 密码使用项目已有的加密工具处理，禁止明文存储或自行实现加密。
- 认证与权限只在后端判定，不依赖前端隐藏按钮。
- 文件上传必须校验类型、大小，并用项目既有的上传/路径工具，防止路径穿越。
- Redis key 使用项目已有的常量前缀，不要随意命名。

## 7. 定时任务与代码生成

- 任务入口放在 `module_task` 的可导入模块级函数，薄入口调用业务服务，由独立 Worker 执行；不自建调度器、线程调度或常驻循环，不改 `JOB_WHITE_LIST`。
- 任务说明幂等、分批上限和重试／结果核对策略，调度去重不等于业务副作用“恰好一次”。
- 使用代码生成器产出的代码作为起点，再按本规范调整；不要大段重写生成代码的结构。

## 8. 完成后自检

- 在后端目录激活同一环境，运行 `ruff check .` 与相关 pytest；合并前运行 [AGENTS.md 的 CI 常规集合](../../AGENTS.md#命令)。CI 另执行 `ruff format --check .`，不擅自修复无关基线问题。
- 运行验证用 `ruoyi app run --env=dev`；涉及任务同时另开终端运行 `ruoyi job worker --env=dev`，HTTP 可用不能证明 Worker 就绪或执行成功。
- PowerShell 不用 `&&` 串联；报告实际检查结果、未运行原因与基线问题，不绕过失败测试。
