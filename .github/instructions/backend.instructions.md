---
description: "编写或修改后端 Python、FastAPI 接口、服务、DAO、ORM、VO 与业务定时任务时使用。"
applyTo: "ruoyi-fastapi-backend/**/*.py"
---

# 后端（FastAPI）编码规范

约束新增和本次修改的代码，不授权全库重构。目录权限、方案确认和命令以 [AGENTS.md](../../AGENTS.md) 为准；复用入口见 [架构地图](../../docs/architecture-map.md)。测试另遵守 [测试规范](testing.instructions.md)，SQL 与表结构另遵守 [SQL 规范](sql.instructions.md)。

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
- 调用链是 controller → service → dao → DO；VO 可被相关层使用。
- 禁止：controller 直接调用 DAO 或数据库；DAO 反向调用 service；跨模块调用对方 controller。
- 跨模块先查公开服务或扩展契约。现有系统管理能力是二次开发可复用的平台底座，修改权限仍按 AGENTS.md 执行。
- **新增代码**不得新增"底座反向依赖业务"的关系，修改已有文件时新增的依赖也算。
- D-01 的[已知宿主/装配依赖例外](../../docs/architecture-map.md#已知宿主装配依赖例外d-01)只允许保留，不复制、不扩大、不重划边界；确需新增例外，先给书面方案并获确认。

## 2. 接口编写（controller）

- 路由与分层参照 [岗位控制器](../../ruoyi-fastapi-backend/module_admin/controller/post_controller.py)、[岗位服务](../../ruoyi-fastapi-backend/module_admin/service/post_service.py)、[岗位 DAO](../../ruoyi-fastapi-backend/module_admin/dao/post_dao.py)。
- 样板不是完整验收标准：日期范围过滤、并发唯一性和测试按需求落实，不照搬缺口；生成器产物也须审查。
- 路由对象：`APIRouterPro(prefix='/模块/功能', order_num=…, tags=['…'], dependencies=[PreAuthDependency()])`。
- URL 小写、用名词，沿用现有风格，例如 `/system/post/list`。
- 每个接口必须声明权限：`dependencies=[UserInterfaceAuthDependency('模块:功能:操作')]`，如 `system:post:list`、`system:post:add`；同时写 summary、description、response_model。
- 装饰器顺序照抄岗位控制器：
  - 新增、编辑：`@ValidateFields(validate_model='<参数名>')` → `@ApiCacheEvict(...)` → `@Log(title=…, business_type=BusinessType.X)`
  - 删除：`@ApiCacheEvict(...)` → `@Log(...)`
  - 列表、详情：`@ApiCache(namespace=…)`（规则见 §3）
  - 导出：`@ApiRateLimit(...)` → `@Log(..., BusinessType.EXPORT)`
- 增删改接口必须记录操作日志（`Log` 装饰器）。
- 依赖注入：`query_db: Annotated[AsyncSession, DBSessionDependency()]`、`current_user: Annotated[CurrentUserModel, CurrentUserDependency()]`；新增、编辑时在 controller 填 create_by / update_by。
- 返回统一用 `ResponseUtil.success(...)` / `ResponseUtil.streaming(...)`；response_model 用 `PageResponseModel[...]`、`DataResponseModel[...]`、`ResponseBaseModel`；不返回裸 dict 或 ORM 对象。
- 列表接口必须分页（`XxxPageQueryModel` + `PageUtil`）；导出时 service 传 `is_page=False` 取全量。
- 涉及部门、用户范围的查询必须应用数据权限，用法见 dept_controller.py、user_controller.py，不得绕过。数据权限条件由 DAO 实际应用，前端隐藏按钮不替代后端鉴权。

## 3. 接口缓存

以下依据 `common/annotation/cache_annotation.py`：

- `ApiCache(namespace: str, expire_seconds=10, vary_by_user=True)` 只用于幂等且返回 JSON 的接口；默认只缓存 GET、只缓存成功响应、按当前用户隔离。流式响应和带后台任务的响应不会被缓存。
- `ApiCacheEvict(namespaces=…)` 或 `namespace_prefixes=…` 至少指定一个，否则报错；只在写操作返回成功码后清理。
- 写操作必须清理它影响到的所有读接口命名空间（列表、详情及关联视图），参考 `ApiGroup.POST_MUTATION` 的做法。
- 命名空间是普通字符串，格式"模块:功能:动作"，如 `'system:post:list'`。系统模块的常量集中在 `common/constant.py` 的 `ApiNamespace`、`ApiGroup`，该文件属底座，不修改。
- 业务模块在自己的模块内定义同风格的命名空间常量（位置如 `module_<业务名>/constant.py`），不改 `common/constant.py`。业务模块自定义命名空间目前没有先例，位置与命名【待确认】，首个业务模块落地时定稿。
- 不确定能不能缓存的接口不要加 `ApiCache`；个性化或敏感数据不得关闭 `vary_by_user`。

## 4. 业务逻辑（service）

- 业务规则、唯一性与存在性校验写在 service。失败抛 `ServiceException(message='…')`；提示语用中文，写清对象和原因，如"新增岗位XX失败，岗位名称已存在"。
- 事务边界在 service：写操作 `try:` 调 dao 后 `await query_db.commit()`；`except:` 里 `await query_db.rollback()` 后原样 `raise`。多步写入放在同一事务，原子提交。
- 使用已有事务上下文的服务，不重复提交调用方的事务；外部通知在提交之后执行。
- 写操作返回 `CrudResponseModel(is_success=True, message='…')`。
- 编辑显式限制可写字段：只更新传入字段（`model_dump(exclude_unset=True, ...)`）；由服务端决定的派生字段（如部门树的 ancestors）不信任前端传值，见 dept_service 与其测试。
- 并发唯一性不能只靠"先查再写"：约束、锁或冲突处理先设计；涉及表结构先确认。
- 命名沿用岗位模块：`XxxService` 是类、方法为 `@classmethod`、以 `_services` 结尾。方法写中文 docstring，`:param`、`:return` 风格；复杂方法补充异常说明。

## 5. 数据访问（dao）

- 全部使用 SQLAlchemy 异步会话（`AsyncSession`），数据库操作要 `await`；禁止在 `async` 函数中调用同步阻塞的数据库或网络操作。
- 禁止拼接 SQL 字符串，用 ORM 表达式或参数化查询。
- 动态排序字段、表名等标识符必须来自可信映射或允许列表；会话不跨请求、并发任务或进程共享。
- 列表查询用 `PageUtil.paginate(db, query, page_num, page_size, is_page)`；新增用 `db.add(...)` + `await db.flush()`；更新、删除用 `update()` / `delete()`。
- DAO 可以 flush，但不自行 commit；命名沿用岗位模块：写方法以 `_dao` 结尾，查询方法以 `get_` 开头。

## 6. 数据库模型（DO）

- 继承 `AuditTimeMixin, Base`；审计时间复用 `AuditTimeMixin`，操作者取当前用户。每列写 `comment`，类上写 `__table_args__ = {'comment': '…'}`。
- 备注、软删除等按业务决定，不要求每张表包含同一组字段。软删除沿用 `del_flag`（见 dept_do.py、dept_dao.py）；岗位是物理删除。
- 业务唯一键必须在 DO 与迁移脚本里加 UNIQUE 约束；service 的唯一性校验只负责给出友好提示。
- 时刻列用 `DbUtcDateTime`；纯日期、一天内时间不要当作时刻处理（见 §7）。
- 业务表名用 `<业务名>_<实体>` 小写蛇形，不用 `sys_` 前缀（该前缀归系统管理，现有系统表保持原名）。
- `server_default` 里的 `SqlalchemyUtil.get_server_default_null(...)` 是现有的 MySQL／PostgreSQL 兼容写法：新 DO 照抄岗位 DO 即可，不新增 MySQL 分支，也不顺手清理（D-02）。
- 仅以 PostgreSQL 为目标；MySQL 历史实现不新增、不恢复、不顺手清理。
- 表结构变更只用手写 PostgreSQL 增量脚本（`ruoyi-fastapi-backend/sql/migrations/`）并登记 `sys_schema_migration`，细则见 [SQL 规范](sql.instructions.md)。同一次提交包含 DO 变更和脚本。
- 不新增 alembic 迁移，不运行 `ruoyi db` 命令组（AGENTS.md「禁止」）；`create_all` 只补建缺失的表，不替代升级。
- 结构变更本身仍先出方案并获确认（AGENTS.md「何时走 OpenSpec」）。

## 7. VO（Pydantic）

- 继承 `BaseModel`，`model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)`：Python 内部 snake_case，对外 JSON 驼峰，不要另搞别名机制。
- 字段写成 `xxx: 类型 | None = Field(default=None, description='…')`；枚举用 `Literal['0', '1']`。
- 字段加校验（长度、格式、必填）：用 `@NotBlank`、`@Size` 等，写在 `get_xxx()` 方法里，由 `validate_fields()` 汇总；controller 用 `@ValidateFields` 触发（见 post_vo.py）。
- 校验必须接入实际端点并配反例测试；查询 VO 的字段必须在 DAO 落实过滤，或明确说明不支持。
- 查询模型：`XxxQueryModel(DateRangeQueryMixin, XxxModel)` → `XxxPageQueryModel`（page_num、page_size）；批量删除用 `DeleteXxxModel`（ids 为字符串）。
- 最低 Python 3.10：用 `list[T]`、`dict[K, V]`、`T | None`，不用 `Optional`、`List`。修改已有文件时保持相邻风格，不做无关的类型语法替换。
- 公共函数标注参数和返回类型，不用 `Any` 掩盖未知类型；Pydantic、SQLAlchemy 运行时需要的类型不要随意移入 `TYPE_CHECKING`。
- 时间类型（均在 `common/types.py`）：
  - 时刻：VO 用 `ApiUtcDateTime`，DO 列用 `DbUtcDateTime`，转换复用 `TimezoneUtil`；遵守 UTC 存储、传输和展示时区契约。
  - 纯日期用 `BusinessDate`，一天内时间用 `BusinessTime`；日期和时间段不要一概当作时刻。

## 8. 代码风格

- 风格以 [Ruff 配置](../../ruoyi-fastapi-backend/ruff.toml) 为准：4 空格、行宽目标 120、单引号。
- 新代码必须通过 `ruff check` 和 `ruff format --check`（CI 对整个后端执行这两项）。只格式化本次改动的文件，不全库自动修复，不使用 unsafe-fixes，不擅自修复无关的基线问题。
- 命名：文件、函数、变量 snake_case，类 PascalCase，常量全大写下划线。
- 公共函数加类型注解（ANN 规则已启用）；复杂函数写 docstring 说明参数、返回值、异常。
- 函数长度与嵌套（建议值，ruff 不检查）：单个函数不超过 50 行、嵌套不超过 3 层；超了拆成私有方法。
- 导入顺序：标准库 → 第三方 → 本项目。禁止 `from x import *`。
- 注释用中文，只写"为什么"；复杂业务规则必须注释；不写复述代码的注释，不留被注释掉的旧代码。
- 运行日志使用项目 logger 及脱敏能力，不用 `print` 替代日志；不输出密钥、Token 或完整个人资料。
- CLI 的标准输出遵守既有输出契约，不机械禁止 `print`。

## 9. 异常处理

- 业务错误抛出项目已有的自定义异常（如 `ServiceException`、权限异常），由全局异常处理器转换为统一响应。
- 禁止裸 `except:` 和吞异常；捕获具体异常，必要时 `raise ... from e`。
- 宽泛捕获仅用于回滚、清理边界，必须重新抛出或明确转换；不把错误转成"成功"或"空列表"。

## 10. 安全

- 认证与权限只在后端判定，不依赖前端隐藏按钮。
- 密码使用项目已有的加密工具处理，禁止明文存储或自行实现加密。
- 不在代码、测试、示例里写真实密钥或默认账号密码；配置规则见 [环境配置与密钥安全](../../ruoyi-fastapi-backend/docs/environment-secrets.md)。
- 文件上传必须校验类型、大小，并用项目既有的上传、路径工具，防止路径穿越。
- Redis key 使用项目已有的常量前缀，不要随意命名。

## 11. 特殊场景

- **协议或公开端点**（OAuth/OIDC、登录等）：遵守已有的专用认证与响应契约，不机械套后台 RBAC 或统一 JSON；新增例外先说明并获确认。
- **导出、下载**：沿用现有表单与流式响应契约。
- **定时任务**：
  - 入口放在 `module_task` 的可导入模块级函数，薄入口调用业务服务，由独立 Worker 执行；不自建调度器、线程调度或常驻循环，不改 `JOB_WHITE_LIST`。
  - 任务要说明幂等、分批上限和重试／结果核对策略；调度去重不等于业务副作用"恰好一次"。
- **代码生成器**：产出只作为起点，再按本规范调整，不大段重写生成代码的结构。

## 12. 完成后自检

- 在后端目录激活同一环境，运行 `ruff check` 与相关 pytest；合并前运行 [AGENTS.md 的 CI 常规集合](../../AGENTS.md#命令)。
- 提交前在仓库根目录运行 `python -m pre_commit run --all-files`：只检查 Ruff 与 Prettier，不自动修复，不替代测试，用法见 [playbook §5.2](../../docs/playbook.md#52-轻量提交门禁t-20)。
- 运行验证用 `ruoyi app run --env=dev`；涉及任务时另开终端运行 `ruoyi job worker --env=dev`。HTTP 可用不能证明 Worker 就绪或执行成功。
- PowerShell 不用 `&&` 串联；报告实际检查结果、未运行原因与基线问题，不绕过失败测试。
