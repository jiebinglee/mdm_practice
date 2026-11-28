# Architecture Map

> 维护规则：**改了结构就更新本文件**（新增、删除、移动模块或包，或改变分层和依赖）。
> 机械事实见 `ruoyi-fastapi-backend/docs/codemap/`，本文件记录约定和判断。

| 部分 | 生成日期 | 源码提交 | 状态 |
|---|---|---|---|
| 1 分区与可复用能力 | 2026-11-19 | `259220e`（`chore/cleanup-remove-react-vue2-keep-vue3`） | 最新（含未提交改动） |
| 2 新增业务模块清单 | 未生成 | - | 未生成 |
| 3 启动命令与定时任务 | 未生成 | - | 未生成 |

## 第一部分：代码分区与可复用能力

路径以仓库根目录为基准，链接相对本文件；“可复用”区分业务接入入口与领域内部装配，不表示可绕过鉴权、权限或事务边界，修改范围遵循 [AGENTS.md「目录与权限」](../AGENTS.md#目录与权限)。
代码图基线：`infrastructure`、`scheduler`、`admin`、`identity`、`generator`、`plugin`、`plugin-core`、`task`、`cli`、`application` 均记录源码提交 `259220e`，分支与本部分版本头一致；已按需核对包图及源码，不将静态图当成动态路由或生命周期的完整描述，来源为 [ruoyi-fastapi-backend/docs/codemap/README.md](../ruoyi-fastapi-backend/docs/codemap/README.md#L34-L51)。

### 1. 底座

目录职责：`common`、`config`、`utils`、`exceptions`、`middlewares` 提供后端共享机制，Vue3 的共享请求、权限指令、工具和组件供页面复用；代表入口为 [ruoyi-fastapi-backend/common/router.py](../ruoyi-fastapi-backend/common/router.py#L19) 与 [ruoyi-fastapi-frontend/vue3/web/src/main.js](../ruoyi-fastapi-frontend/vue3/web/src/main.js#L1)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| 路由与查询模型 | `APIRouterPro`、`auto_register_routers()` 自动发现一级模块的控制器路由；`as_query()` 适配查询模型。 | [ruoyi-fastapi-backend/common/router.py](../ruoyi-fastapi-backend/common/router.py)、[ruoyi-fastapi-backend/common/annotation/pydantic_annotation.py](../ruoyi-fastapi-backend/common/annotation/pydantic_annotation.py) |
| 数据源、会话与 ORM | `DataSourceRegistry.session()`、`Base`、`get_data_source_base()`；接口注入复用 `DBSessionDependency()`，可指定数据源，事务提交由服务负责。 | [ruoyi-fastapi-backend/config/database.py](../ruoyi-fastapi-backend/config/database.py)、[ruoyi-fastapi-backend/common/aspect/db_session.py](../ruoyi-fastapi-backend/common/aspect/db_session.py) |
| 登录依赖与请求上下文 | `PreAuthDependency()`、`CurrentUserDependency()`、`RequestContext`；复用当前用户和请求时区，不另建全局用户变量。 | [ruoyi-fastapi-backend/common/aspect/pre_auth.py](../ruoyi-fastapi-backend/common/aspect/pre_auth.py)、[ruoyi-fastapi-backend/common/context.py](../ruoyi-fastapi-backend/common/context.py) |
| 接口与角色权限 | `UserInterfaceAuthDependency()`、`RoleInterfaceAuthDependency()`，支持单个或多个权限/角色及严格匹配。 | [ruoyi-fastapi-backend/common/aspect/interface_auth.py](../ruoyi-fastapi-backend/common/aspect/interface_auth.py) |
| 数据权限 | `DataScopeDependency()` 按模型和用户/部门字段构造查询条件；返回的条件须由 DAO 应用，不会自动过滤所有查询。 | [ruoyi-fastapi-backend/common/aspect/data_scope.py](../ruoyi-fastapi-backend/common/aspect/data_scope.py) |
| 统一响应与异常 | `ResponseUtil`；`CrudResponseModel`、`DataResponseModel`、`PageResponseModel`；业务异常复用 `ServiceException`、`ServiceWarning`，统一由 `handle_exception()` 注册处理。 | [ruoyi-fastapi-backend/utils/response_util.py](../ruoyi-fastapi-backend/utils/response_util.py)、[ruoyi-fastapi-backend/common/vo.py](../ruoyi-fastapi-backend/common/vo.py)、[ruoyi-fastapi-backend/exceptions/exception.py](../ruoyi-fastapi-backend/exceptions/exception.py)、[ruoyi-fastapi-backend/exceptions/handle.py](../ruoyi-fastapi-backend/exceptions/handle.py) |
| 分页 | `PageUtil.paginate()` 处理 SQLAlchemy 查询，开启分页时返回 `PageModel`，否则返回列表；`PageUtil.get_page_obj()` 返回内存列表的分页模型。 | [ruoyi-fastapi-backend/utils/page_util.py](../ruoyi-fastapi-backend/utils/page_util.py)、[ruoyi-fastapi-backend/common/vo.py](../ruoyi-fastapi-backend/common/vo.py) |
| 日志与审计装饰器 | `Log` 记录登录/操作日志，支持载荷摘要、白名单和脱敏；运行日志复用 `logger`、`LogSanitizer`。 | [ruoyi-fastapi-backend/common/annotation/log_annotation.py](../ruoyi-fastapi-backend/common/annotation/log_annotation.py)、[ruoyi-fastapi-backend/utils/log_util.py](../ruoyi-fastapi-backend/utils/log_util.py) |
| 接口缓存与失效 | `ApiCache` 仅用于幂等 JSON 接口；`ApiCacheEvict`、`ApiCacheManager` 复用命名空间清理。 | [ruoyi-fastapi-backend/common/annotation/cache_annotation.py](../ruoyi-fastapi-backend/common/annotation/cache_annotation.py) |
| 接口限流 | `ApiRateLimit`、`ApiRateLimitPreset` 提供 Redis 窗口限流及故障策略；本地兜底仅保证单进程。 | [ruoyi-fastapi-backend/common/annotation/rate_limit_annotation.py](../ruoyi-fastapi-backend/common/annotation/rate_limit_annotation.py) |
| 配置与 Redis | `AppConfig`、`DataBaseConfig`、`RedisConfig` 统一配置入口；`RedisUtil` 管理连接池及字典、参数缓存初始化。 | [ruoyi-fastapi-backend/config/env.py](../ruoyi-fastapi-backend/config/env.py)、[ruoyi-fastapi-backend/config/get_redis.py](../ruoyi-fastapi-backend/config/get_redis.py) |
| 时间契约与导出 | `ApiUtcDateTime`、`DbUtcDateTime` 统一 UTC 时刻；`TimezoneUtil` 处理解析与展示时区；`ExcelUtil.export_list2excel()` 复用导出映射。 | [ruoyi-fastapi-backend/common/types.py](../ruoyi-fastapi-backend/common/types.py)、[ruoyi-fastapi-backend/utils/time_util.py](../ruoyi-fastapi-backend/utils/time_util.py)、[ruoyi-fastapi-backend/utils/excel_util.py](../ruoyi-fastapi-backend/utils/excel_util.py) |
| Vue3 请求与下载 | 默认导出的 `service` 统一令牌、时区、传输加解密、错误与重复提交处理；`download()` 统一下载。 | [ruoyi-fastapi-frontend/vue3/web/src/utils/request.js](../ruoyi-fastapi-frontend/vue3/web/src/utils/request.js) |
| Vue3 权限与字典 | `v-hasPermi` 控制操作展示，不能替代后端鉴权；`useDict()` 读取并缓存字典。 | [ruoyi-fastapi-frontend/vue3/web/src/directive/permission/hasPermi.js](../ruoyi-fastapi-frontend/vue3/web/src/directive/permission/hasPermi.js)、[ruoyi-fastapi-frontend/vue3/web/src/utils/dict.js](../ruoyi-fastapi-frontend/vue3/web/src/utils/dict.js) |
| Vue3 公共组件 | 已全局注册分页、字典标签及业务附件上传等组件；新增页面复用既有组件。 | [ruoyi-fastapi-frontend/vue3/web/src/main.js](../ruoyi-fastapi-frontend/vue3/web/src/main.js)、[ruoyi-fastapi-frontend/vue3/web/src/components/Pagination/index.vue](../ruoyi-fastapi-frontend/vue3/web/src/components/Pagination/index.vue)、[ruoyi-fastapi-frontend/vue3/web/src/components/BusinessFileUpload/index.vue](../ruoyi-fastapi-frontend/vue3/web/src/components/BusinessFileUpload/index.vue) |

### 2. 系统管理

目录职责：`module_admin` 按控制器、服务、DAO、实体分层实现账号组织、角色菜单、字典参数、文件及日志等管理能力；分层样板见 [ruoyi-fastapi-backend/module_admin/controller/post_controller.py](../ruoyi-fastapi-backend/module_admin/controller/post_controller.py)、[ruoyi-fastapi-backend/module_admin/service/post_service.py](../ruoyi-fastapi-backend/module_admin/service/post_service.py)、[ruoyi-fastapi-backend/module_admin/dao/post_dao.py](../ruoyi-fastapi-backend/module_admin/dao/post_dao.py)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| 后台登录与当前用户 | `LoginService.authenticate_user()` 复用身份中心凭据校验；`create_access_token()`、`get_current_user()` 提供后台令牌与当前用户解析，业务接口优先使用底座依赖项。 | [ruoyi-fastapi-backend/module_admin/service/login_service.py](../ruoyi-fastapi-backend/module_admin/service/login_service.py) |
| 用户、部门、角色、菜单 | `UserService`、`DeptService.get_dept_tree_services()`、`RoleService`、`MenuService`；复用现有账号组织和权限数据，不另建账号体系。 | [ruoyi-fastapi-backend/module_admin/service/user_service.py](../ruoyi-fastapi-backend/module_admin/service/user_service.py)、[ruoyi-fastapi-backend/module_admin/service/dept_service.py](../ruoyi-fastapi-backend/module_admin/service/dept_service.py)、[ruoyi-fastapi-backend/module_admin/service/role_service.py](../ruoyi-fastapi-backend/module_admin/service/role_service.py)、[ruoyi-fastapi-backend/module_admin/service/menu_service.py](../ruoyi-fastapi-backend/module_admin/service/menu_service.py) |
| 字典查询 | `DictDataService.query_dict_data_list_services()`、`query_dict_data_list_from_cache_services()` 分别复用数据库及缓存查询。 | [ruoyi-fastapi-backend/module_admin/service/dict_service.py](../ruoyi-fastapi-backend/module_admin/service/dict_service.py) |
| 参数配置 | `ConfigService.query_config_list_from_cache_services()` 读取配置缓存；初始化、变更与刷新由配置服务管理。 | [ruoyi-fastapi-backend/module_admin/service/config_service.py](../ruoyi-fastapi-backend/module_admin/service/config_service.py) |
| 公私有文件上传下载 | `CommonService.upload_service()`、`download_managed_file_services()` 统一登记、校验和下载；私有文件访问不绕过现有权限检查。 | [ruoyi-fastapi-backend/module_admin/service/common_service.py](../ruoyi-fastapi-backend/module_admin/service/common_service.py) |
| 业务附件引用与生命周期 | `FileReferenceService.replace_business_file_references_services()` 在调用方事务内替换引用；`FileAclService`、`FileLifecycleService` 复用 ACL 和回收/清理。 | [ruoyi-fastapi-backend/module_admin/service/file_business_service.py](../ruoyi-fastapi-backend/module_admin/service/file_business_service.py)、[ruoyi-fastapi-backend/module_admin/service/file_access_service.py](../ruoyi-fastapi-backend/module_admin/service/file_access_service.py)、[ruoyi-fastapi-backend/module_admin/service/file_service.py](../ruoyi-fastapi-backend/module_admin/service/file_service.py) |
| 日志队列与聚合 | `LogQueueService`、`LogAggregatorService` 承接日志写入与消费；接口侧使用统一日志装饰器，不另建审计管线。 | [ruoyi-fastapi-backend/module_admin/service/log_service.py](../ruoyi-fastapi-backend/module_admin/service/log_service.py) |

### 3. 身份中心

目录职责：`module_identity` 承载本地凭据复用与 OAuth/OIDC 协议、客户端、会话和身份安全事件；协议入口见 [ruoyi-fastapi-backend/module_identity/controller/token_controller.py](../ruoyi-fastapi-backend/module_identity/controller/token_controller.py)，交互前端接口见 [ruoyi-fastapi-frontend/vue3/web/src/api/authCenter.js](../ruoyi-fastapi-frontend/vue3/web/src/api/authCenter.js)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| 凭据与身份变更 | `CredentialAuthenticationService` 共享后台/OIDC 凭据检查但不签发令牌；`IdentitySecurityEventService` 统一身份安全事件处理。 | [ruoyi-fastapi-backend/module_identity/service/identity_service.py](../ruoyi-fastapi-backend/module_identity/service/identity_service.py) |
| 协议依赖与主体 | `OidcClientDependency()`、`OidcAccessTokenDependency()`、`InteractionCsrfDependency()` 服务于协议端点，不能当作后台 RBAC 替代品；`OidcUserPrincipal`、`OAuthClientPrincipal`、`MachinePrincipal` 区分主体。 | [ruoyi-fastapi-backend/module_identity/dependencies.py](../ruoyi-fastapi-backend/module_identity/dependencies.py)、[ruoyi-fastapi-backend/module_identity/security/principal.py](../ruoyi-fastapi-backend/module_identity/security/principal.py) |
| 令牌协议 | `TokenService`、`IntrospectionService`、`RevocationService`、`UserInfoService` 统一签发流程、内省、撤销及用户信息处理。 | [ruoyi-fastapi-backend/module_identity/service/token_service.py](../ruoyi-fastapi-backend/module_identity/service/token_service.py)、[ruoyi-fastapi-backend/module_identity/service/token_protocol_service.py](../ruoyi-fastapi-backend/module_identity/service/token_protocol_service.py) |
| 发现、会话与审计 | `DiscoveryService` 提供协议元数据；`SsoSessionService`、`LogoutService` 管理 SSO 会话/注销；`AuditService` 复用身份审计。 | [ruoyi-fastapi-backend/module_identity/service/discovery_service.py](../ruoyi-fastapi-backend/module_identity/service/discovery_service.py)、[ruoyi-fastapi-backend/module_identity/service/session_service.py](../ruoyi-fastapi-backend/module_identity/service/session_service.py)、[ruoyi-fastapi-backend/module_identity/service/audit_service.py](../ruoyi-fastapi-backend/module_identity/service/audit_service.py) |

### 4. 代码生成器

目录职责：`module_generator` 管理数据源表元数据、生成配置和代码产物；后端入口见 [ruoyi-fastapi-backend/module_generator/service/gen_service.py](../ruoyi-fastapi-backend/module_generator/service/gen_service.py)，Vue3 对接见 [ruoyi-fastapi-frontend/vue3/web/src/api/tool/gen.js](../ruoyi-fastapi-frontend/vue3/web/src/api/tool/gen.js)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| 表导入与同步 | `GenTableService.import_gen_table_services()`、`sync_db_services()` 复用元数据导入与生成配置同步，属于生成器管理流程。 | [ruoyi-fastapi-backend/module_generator/service/gen_service.py](../ruoyi-fastapi-backend/module_generator/service/gen_service.py) |
| 建表与产物生成 | `GenTableService.create_table_services()` 解析并校验 SQL 后写目标数据源；`preview_code_services()`、`batch_gen_code_services()` 提供预览与 ZIP，调用前须走管理权限和写操作保护。 | [ruoyi-fastapi-backend/module_generator/service/gen_service.py](../ruoyi-fastapi-backend/module_generator/service/gen_service.py)、[ruoyi-fastapi-backend/module_generator/dao/gen_dao.py](../ruoyi-fastapi-backend/module_generator/dao/gen_dao.py) |
| 类型与模板管线 | `GenUtils`、`TemplateInitializer.init_jinja2()`、`TemplateUtils.prepare_context()` 复用字段转换、树表/主子表上下文与模板装载；虽位于工具包，仍是生成器领域内部能力。 | [ruoyi-fastapi-backend/utils/gen_util.py](../ruoyi-fastapi-backend/utils/gen_util.py)、[ruoyi-fastapi-backend/utils/template_util.py](../ruoyi-fastapi-backend/utils/template_util.py) |

### 5. 任务调度

目录职责：`config.scheduler` 实现独立 Worker 调度运行时，`module_task` 放可调用业务任务，管理接口仍在系统管理；边界见 [ruoyi-fastapi-backend/config/scheduler/worker.py](../ruoyi-fastapi-backend/config/scheduler/worker.py)、[ruoyi-fastapi-backend/module_task/file_task.py](../ruoyi-fastapi-backend/module_task/file_task.py)、[ruoyi-fastapi-backend/module_admin/controller/job_controller.py](../ruoyi-fastapi-backend/module_admin/controller/job_controller.py)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| 配置管理与手动执行请求 | `JobService` 校验并持久化配置；`execute_job_once_services()` 先提交执行请求，再发唤醒，不在 Web 中执行业务任务。 | [ruoyi-fastapi-backend/module_admin/service/job_service.py](../ruoyi-fastapi-backend/module_admin/service/job_service.py) |
| 提交后的唤醒通知 | `SchedulerCommandClient.request_scheduler_sync()`、`request_execution_dispatch()` 发送最佳努力 Redis 唤醒；通知不是可靠队列，丢失由 Worker 扫描补偿。 | [ruoyi-fastapi-backend/config/scheduler/client.py](../ruoyi-fastapi-backend/config/scheduler/client.py)、[ruoyi-fastapi-backend/config/scheduler/synchronization.py](../ruoyi-fastapi-backend/config/scheduler/synchronization.py)、[ruoyi-fastapi-backend/config/scheduler/dispatcher.py](../ruoyi-fastapi-backend/config/scheduler/dispatcher.py) |
| 共用配置校验 | `JobAdapter.normalize()`、`prepare()`、`validate_allowed_target()` 复用默认值、参数与目标校验；管理入口调用目标受 `JobConstant.JOB_WHITE_LIST` 约束。 | [ruoyi-fastapi-backend/config/scheduler/job_adapter.py](../ruoyi-fastapi-backend/config/scheduler/job_adapter.py)、[ruoyi-fastapi-backend/common/constant.py](../ruoyi-fastapi-backend/common/constant.py) |
| Worker 装配与派发 | `serve_worker()`、`SchedulerManager`、`SchedulerSynchronizer`、`SchedulerDispatcher` 负责租约选主、同步与派发；业务模块不自行初始化调度器。 | [ruoyi-fastapi-backend/config/scheduler/worker.py](../ruoyi-fastapi-backend/config/scheduler/worker.py)、[ruoyi-fastapi-backend/config/scheduler/manager.py](../ruoyi-fastapi-backend/config/scheduler/manager.py)、[ruoyi-fastapi-backend/config/scheduler/synchronization.py](../ruoyi-fastapi-backend/config/scheduler/synchronization.py)、[ruoyi-fastapi-backend/config/scheduler/dispatcher.py](../ruoyi-fastapi-backend/config/scheduler/dispatcher.py) |
| 业务任务接入样例 | `scan_retention_reminders()`、`purge_recycle_bin()`、`reconcile_file_storage()` 展示异步任务调用现有文件服务；接入形式为可导入的函数及调用字符串。 | [ruoyi-fastapi-backend/module_task/file_task.py](../ruoyi-fastapi-backend/module_task/file_task.py)、[ruoyi-fastapi-backend/config/scheduler/job_adapter.py](../ruoyi-fastapi-backend/config/scheduler/job_adapter.py) |

### 6. 插件

目录职责：`module_plugin` 提供管理接口与 Web 门面，`plugins.core` 实现发现、契约、生命周期和运行时；入口见 [ruoyi-fastapi-backend/module_plugin/service/plugin_service.py](../ruoyi-fastapi-backend/module_plugin/service/plugin_service.py)、[ruoyi-fastapi-backend/plugins/core/runtime/application.py](../ruoyi-fastapi-backend/plugins/core/runtime/application.py)，Vue3 对接见 [ruoyi-fastapi-frontend/vue3/web/src/api/system/plugin.js](../ruoyi-fastapi-frontend/vue3/web/src/api/system/plugin.js)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| 发现、清单与注册表 | `PluginScanner`、`PluginManifest`、`PluginRegistry` 复用发现、声明校验及源码/数据库状态合并，不由业务自行扫描插件目录。 | [ruoyi-fastapi-backend/plugins/core/discovery/scanner.py](../ruoyi-fastapi-backend/plugins/core/discovery/scanner.py)、[ruoyi-fastapi-backend/plugins/core/manifest/schema.py](../ruoyi-fastapi-backend/plugins/core/manifest/schema.py)、[ruoyi-fastapi-backend/plugins/core/discovery/registry.py](../ruoyi-fastapi-backend/plugins/core/discovery/registry.py) |
| 插件显式扩展契约 | `PluginDefinition` 提供路由或 ASGI 工厂与模型注册入口；`PluginHostContext`、`PluginRequestContext`、`PluginTaskContext` 区分宿主、请求、后台任务身份。 | [ruoyi-fastapi-backend/plugins/core/sdk/definition.py](../ruoyi-fastapi-backend/plugins/core/sdk/definition.py)、[ruoyi-fastapi-backend/plugins/core/sdk/context.py](../ruoyi-fastapi-backend/plugins/core/sdk/context.py) |
| 权限、事务与宿主服务 | `PluginRequestContext.require_permission()`、`transaction()` 复用权限/显式事务；`build_host_services()` 注入版本化用户资料、字典和插件命名空间缓存，非任意服务执行器或不可信代码沙箱。 | [ruoyi-fastapi-backend/plugins/core/sdk/context.py](../ruoyi-fastapi-backend/plugins/core/sdk/context.py)、[ruoyi-fastapi-backend/plugins/core/runtime/host_services.py](../ruoyi-fastapi-backend/plugins/core/runtime/host_services.py) |
| 管理与应用接入门面 | `get_plugin_runtime_service()`、`get_plugin_operation_service()` 复用管理运行时；`PluginApplicationRuntime` 隔离应用装配与插件启动/关闭细节。 | [ruoyi-fastapi-backend/module_plugin/service/plugin_service.py](../ruoyi-fastapi-backend/module_plugin/service/plugin_service.py)、[ruoyi-fastapi-backend/plugins/core/runtime/application.py](../ruoyi-fastapi-backend/plugins/core/runtime/application.py) |

### 7. CLI

目录职责：`cli` 提供统一 Typer 命令、运行上下文、输出、保护与交互扩展；安装入口和装配分别见 [ruoyi-fastapi-backend/pyproject.toml](../ruoyi-fastapi-backend/pyproject.toml#L11-L12)、[ruoyi-fastapi-backend/cli/core/app_builder.py](../ruoyi-fastapi-backend/cli/core/app_builder.py#L296)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| 根命令与扩展装配 | `CliMainRunner`、`CliApplicationBuilder` 统一命令组及补全、向导、TUI 注册；新命令接入既有注册器，不另建启动入口。 | [ruoyi-fastapi-backend/cli/main.py](../ruoyi-fastapi-backend/cli/main.py)、[ruoyi-fastapi-backend/cli/core/app_builder.py](../ruoyi-fastapi-backend/cli/core/app_builder.py) |
| 上下文与危险命令保护 | `CliContextFactory.build_readonly()`、`build_dangerous()`；`DangerousCommandGuardService` 统一生产环境保护和确认规则，仅作用于接入该机制的命令。 | [ruoyi-fastapi-backend/cli/core/context_factory.py](../ruoyi-fastapi-backend/cli/core/context_factory.py)、[ruoyi-fastapi-backend/cli/guards.py](../ruoyi-fastapi-backend/cli/guards.py) |
| 异步执行与标准输出 | `CliExecutionService`、`CommandResult`、`OutputRenderer` 统一协程执行、文本/JSON 结果和退出码。 | [ruoyi-fastapi-backend/cli/core/execution.py](../ruoyi-fastapi-backend/cli/core/execution.py)、[ruoyi-fastapi-backend/cli/output.py](../ruoyi-fastapi-backend/cli/output.py) |
| 领域依赖网关 | `GenInfrastructureGateway` 展示 CLI 延迟获取现有领域服务的方式；只供命令运行时编排，不作为 HTTP 业务服务层。 | [ruoyi-fastapi-backend/cli/runtime/gen/gateway.py](../ruoyi-fastapi-backend/cli/runtime/gen/gateway.py) |

### 8. 应用装配

目录职责：后端入口、应用工厂及子应用负责组合既有机制，Vue3 入口负责页面框架装配；来源为 [ruoyi-fastapi-backend/app.py](../ruoyi-fastapi-backend/app.py)、[ruoyi-fastapi-backend/server.py](../ruoyi-fastapi-backend/server.py)、[ruoyi-fastapi-frontend/vue3/web/src/main.js](../ruoyi-fastapi-frontend/vue3/web/src/main.js)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| FastAPI 工厂与生命周期 | `create_app()` 组合路由、子应用、中间件、异常和插件；`lifespan()` 管理数据库、Redis、OIDC、插件和 Web 后台资源，调度 Worker 单独装配。 | [ruoyi-fastapi-backend/server.py](../ruoyi-fastapi-backend/server.py)、[ruoyi-fastapi-backend/config/scheduler/worker.py](../ruoyi-fastapi-backend/config/scheduler/worker.py) |
| 中间件与子应用注册 | `handle_middleware()`、`handle_sub_applications()` 统一挂载；扩展从既有注册点接入，不在各业务控制器重复装配。 | [ruoyi-fastapi-backend/middlewares/handle.py](../ruoyi-fastapi-backend/middlewares/handle.py)、[ruoyi-fastapi-backend/sub_applications/handle.py](../ruoyi-fastapi-backend/sub_applications/handle.py) |
| Vue3 框架与权限路由 | 入口集中安装 Vue、Element Plus、状态、路由、指令与全局组件；`usePermissionStore` 获取后台菜单并装载动态路由。 | [ruoyi-fastapi-frontend/vue3/web/src/main.js](../ruoyi-fastapi-frontend/vue3/web/src/main.js)、[ruoyi-fastapi-frontend/vue3/web/src/store/modules/permission.js](../ruoyi-fastapi-frontend/vue3/web/src/store/modules/permission.js) |

### 边界差异与待确认事项

以下事实已由源码确认；待确认的是规范口径及后续处理，本次仅记录，不修改底座、业务规则或数据库兼容实现。

| 编号 | 已确认的事实与证据 | 待确认决策 |
|---|---|---|
| D1【待确认】 | [AGENTS.md「目录与权限」](../AGENTS.md#目录与权限) 要求底座不反向依赖业务，但认证依赖调用管理登录服务、身份中心导入管理用户模型、调度核心导入管理 DAO、工具导入生成器 VO、插件宿主服务调用管理服务、CLI 网关延迟导入生成器服务；分别见 [ruoyi-fastapi-backend/common/aspect/pre_auth.py](../ruoyi-fastapi-backend/common/aspect/pre_auth.py#L12-L13)、[ruoyi-fastapi-backend/module_identity/service/identity_service.py](../ruoyi-fastapi-backend/module_identity/service/identity_service.py#L15-L18)、[ruoyi-fastapi-backend/config/scheduler/synchronization.py](../ruoyi-fastapi-backend/config/scheduler/synchronization.py#L7-L8)、[ruoyi-fastapi-backend/utils/gen_util.py](../ruoyi-fastapi-backend/utils/gen_util.py#L5)、[ruoyi-fastapi-backend/plugins/core/runtime/host_services.py](../ruoyi-fastapi-backend/plugins/core/runtime/host_services.py)、[ruoyi-fastapi-backend/cli/runtime/gen/gateway.py](../ruoyi-fastapi-backend/cli/runtime/gen/gateway.py)。 | 哪些属于允许的宿主/装配依赖例外，哪些应另行重划边界；不能据当前目录名宣称已满足单向依赖。 |
| D2【待确认】 | [AGENTS.md「项目概述」](../AGENTS.md#项目概述) 规定仅 PostgreSQL；源码仍有 MySQL 驱动适配、生成器元数据适配及插件数据库兼容声明，分别见 [ruoyi-fastapi-backend/config/database.py](../ruoyi-fastapi-backend/config/database.py#L156-L177)、[ruoyi-fastapi-backend/module_generator/dao/gen_dao.py](../ruoyi-fastapi-backend/module_generator/dao/gen_dao.py#L39-L128)、[ruoyi-fastapi-backend/plugins/core/manifest/schema.py](../ruoyi-fastapi-backend/plugins/core/manifest/schema.py#L478-L489)。 | 是否清理旧兼容分支，或明确“仅 PostgreSQL”是本项目使用范围；本文件不据兼容代码将 MySQL 列为项目支持目标。 |

## 新增一个标准业务模块的步骤清单

## 启动命令与定时任务
