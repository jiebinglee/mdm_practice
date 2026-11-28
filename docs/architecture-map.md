# Architecture Map

维护规则：**改了结构就更新本文件**（新增、删除、移动模块或包，或改变分层和依赖）。
机械事实见 ruoyi-fastapi-backend/docs/codemap/，本文件记录约定和判断。

| 部分 | 生成日期 | 源码提交 | 状态 |
|---|---|---|---|
| 1 分区与可复用能力 | 2026-11-19 | 2c101d9（chore/cleanup-remove-react-vue2-keep-vue3） | 最新 |
| 2 新增业务模块清单 | 2026-11-29 | c737142（chore/cleanup-remove-react-vue2-keep-vue3） | 最新 |
| 3 启动命令与定时任务 | 2026-11-29 | 5b7fa1f（chore/cleanup-remove-react-vue2-keep-vue3） | 最新 |

## 第一部分：代码分区与可复用能力

路径以仓库根目录为基准，链接相对本文件；“可复用”区分业务接入入口与领域内部装配，不表示可绕过鉴权、权限或事务边界，修改范围遵循 [AGENTS.md「目录与权限」](../AGENTS.md#目录与权限)。
代码图基线：infrastructure、scheduler、admin、identity、generator、plugin、plugin-core、task、cli、application 均记录源码提交 2c101d9，分支与本部分版本头一致；已按需核对包图及源码，不将静态图当成动态路由或生命周期的完整描述，来源为 [ruoyi-fastapi-backend/docs/codemap/README.md](../ruoyi-fastapi-backend/docs/codemap/README.md#L34-L51)。

### 1. 底座

目录职责：common、config、utils、exceptions、middlewares 提供后端共享机制，Vue3 的共享请求、权限指令、工具和组件供页面复用；代表入口为 [ruoyi-fastapi-backend/common/router.py](../ruoyi-fastapi-backend/common/router.py#L19) 与 [ruoyi-fastapi-frontend/vue3/web/src/main.js](../ruoyi-fastapi-frontend/vue3/web/src/main.js#L1)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| 路由与查询模型 | APIRouterPro、auto_register_routers() 自动发现一级模块的控制器路由；as_query() 适配查询模型。 | [ruoyi-fastapi-backend/common/router.py](../ruoyi-fastapi-backend/common/router.py)、[ruoyi-fastapi-backend/common/annotation/pydantic_annotation.py](../ruoyi-fastapi-backend/common/annotation/pydantic_annotation.py) |
| 数据源、会话与 ORM | DataSourceRegistry.session()、Base、get_data_source_base()；接口注入复用 DBSessionDependency()，可指定数据源，事务提交由服务负责。 | [ruoyi-fastapi-backend/config/database.py](../ruoyi-fastapi-backend/config/database.py)、[ruoyi-fastapi-backend/common/aspect/db_session.py](../ruoyi-fastapi-backend/common/aspect/db_session.py) |
| 登录依赖与请求上下文 | PreAuthDependency()、CurrentUserDependency()、RequestContext；复用当前用户和请求时区，不另建全局用户变量。 | [ruoyi-fastapi-backend/common/aspect/pre_auth.py](../ruoyi-fastapi-backend/common/aspect/pre_auth.py)、[ruoyi-fastapi-backend/common/context.py](../ruoyi-fastapi-backend/common/context.py) |
| 接口与角色权限 | UserInterfaceAuthDependency()、RoleInterfaceAuthDependency()，支持单个或多个权限/角色及严格匹配。 | [ruoyi-fastapi-backend/common/aspect/interface_auth.py](../ruoyi-fastapi-backend/common/aspect/interface_auth.py) |
| 数据权限 | DataScopeDependency() 按模型和用户/部门字段构造查询条件；返回的条件须由 DAO 应用，不会自动过滤所有查询。 | [ruoyi-fastapi-backend/common/aspect/data_scope.py](../ruoyi-fastapi-backend/common/aspect/data_scope.py) |
| 统一响应与异常 | ResponseUtil；CrudResponseModel、DataResponseModel、PageResponseModel；业务异常复用 ServiceException、ServiceWarning，统一由 handle_exception() 注册处理。 | [ruoyi-fastapi-backend/utils/response_util.py](../ruoyi-fastapi-backend/utils/response_util.py)、[ruoyi-fastapi-backend/common/vo.py](../ruoyi-fastapi-backend/common/vo.py)、[ruoyi-fastapi-backend/exceptions/exception.py](../ruoyi-fastapi-backend/exceptions/exception.py)、[ruoyi-fastapi-backend/exceptions/handle.py](../ruoyi-fastapi-backend/exceptions/handle.py) |
| 分页 | PageUtil.paginate() 处理 SQLAlchemy 查询，开启分页时返回 PageModel，否则返回列表；PageUtil.get_page_obj() 返回内存列表的分页模型。 | [ruoyi-fastapi-backend/utils/page_util.py](../ruoyi-fastapi-backend/utils/page_util.py)、[ruoyi-fastapi-backend/common/vo.py](../ruoyi-fastapi-backend/common/vo.py) |
| 日志与审计装饰器 | Log 记录登录/操作日志，支持载荷摘要、白名单和脱敏；运行日志复用 logger、LogSanitizer。 | [ruoyi-fastapi-backend/common/annotation/log_annotation.py](../ruoyi-fastapi-backend/common/annotation/log_annotation.py)、[ruoyi-fastapi-backend/utils/log_util.py](../ruoyi-fastapi-backend/utils/log_util.py) |
| 接口缓存与失效 | ApiCache 仅用于幂等 JSON 接口；ApiCacheEvict、ApiCacheManager 复用命名空间清理。 | [ruoyi-fastapi-backend/common/annotation/cache_annotation.py](../ruoyi-fastapi-backend/common/annotation/cache_annotation.py) |
| 接口限流 | ApiRateLimit、ApiRateLimitPreset 提供 Redis 窗口限流及故障策略；本地兜底仅保证单进程。 | [ruoyi-fastapi-backend/common/annotation/rate_limit_annotation.py](../ruoyi-fastapi-backend/common/annotation/rate_limit_annotation.py) |
| 配置与 Redis | AppConfig、DataBaseConfig、RedisConfig 统一配置入口；RedisUtil 管理连接池及字典、参数缓存初始化。 | [ruoyi-fastapi-backend/config/env.py](../ruoyi-fastapi-backend/config/env.py)、[ruoyi-fastapi-backend/config/get_redis.py](../ruoyi-fastapi-backend/config/get_redis.py) |
| 时间契约与导出 | ApiUtcDateTime、DbUtcDateTime 统一 UTC 时刻；TimezoneUtil 处理解析与展示时区；ExcelUtil.export_list2excel() 复用导出映射。 | [ruoyi-fastapi-backend/common/types.py](../ruoyi-fastapi-backend/common/types.py)、[ruoyi-fastapi-backend/utils/time_util.py](../ruoyi-fastapi-backend/utils/time_util.py)、[ruoyi-fastapi-backend/utils/excel_util.py](../ruoyi-fastapi-backend/utils/excel_util.py) |
| Vue3 请求与下载 | 默认导出的 service 统一令牌、时区、传输加解密、错误与重复提交处理；download() 统一下载。 | [ruoyi-fastapi-frontend/vue3/web/src/utils/request.js](../ruoyi-fastapi-frontend/vue3/web/src/utils/request.js) |
| Vue3 权限与字典 | v-hasPermi 控制操作展示，不能替代后端鉴权；useDict() 读取并缓存字典。 | [ruoyi-fastapi-frontend/vue3/web/src/directive/permission/hasPermi.js](../ruoyi-fastapi-frontend/vue3/web/src/directive/permission/hasPermi.js)、[ruoyi-fastapi-frontend/vue3/web/src/utils/dict.js](../ruoyi-fastapi-frontend/vue3/web/src/utils/dict.js) |
| Vue3 公共组件 | 已全局注册分页、字典标签及业务附件上传等组件；新增页面复用既有组件。 | [ruoyi-fastapi-frontend/vue3/web/src/main.js](../ruoyi-fastapi-frontend/vue3/web/src/main.js)、[ruoyi-fastapi-frontend/vue3/web/src/components/Pagination/index.vue](../ruoyi-fastapi-frontend/vue3/web/src/components/Pagination/index.vue)、[ruoyi-fastapi-frontend/vue3/web/src/components/BusinessFileUpload/index.vue](../ruoyi-fastapi-frontend/vue3/web/src/components/BusinessFileUpload/index.vue) |

### 2. 系统管理

目录职责：module_admin 按控制器、服务、DAO、实体分层实现账号组织、角色菜单、字典参数、文件及日志等管理能力；分层样板见 [ruoyi-fastapi-backend/module_admin/controller/post_controller.py](../ruoyi-fastapi-backend/module_admin/controller/post_controller.py)、[ruoyi-fastapi-backend/module_admin/service/post_service.py](../ruoyi-fastapi-backend/module_admin/service/post_service.py)、[ruoyi-fastapi-backend/module_admin/dao/post_dao.py](../ruoyi-fastapi-backend/module_admin/dao/post_dao.py)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| 后台登录与当前用户 | LoginService.authenticate_user() 复用身份中心凭据校验；create_access_token()、get_current_user() 提供后台令牌与当前用户解析，业务接口优先使用底座依赖项。 | [ruoyi-fastapi-backend/module_admin/service/login_service.py](../ruoyi-fastapi-backend/module_admin/service/login_service.py) |
| 用户、部门、角色、菜单 | UserService、DeptService.get_dept_tree_services()、RoleService、MenuService；复用现有账号组织和权限数据，不另建账号体系。 | [ruoyi-fastapi-backend/module_admin/service/user_service.py](../ruoyi-fastapi-backend/module_admin/service/user_service.py)、[ruoyi-fastapi-backend/module_admin/service/dept_service.py](../ruoyi-fastapi-backend/module_admin/service/dept_service.py)、[ruoyi-fastapi-backend/module_admin/service/role_service.py](../ruoyi-fastapi-backend/module_admin/service/role_service.py)、[ruoyi-fastapi-backend/module_admin/service/menu_service.py](../ruoyi-fastapi-backend/module_admin/service/menu_service.py) |
| 字典查询 | DictDataService.query_dict_data_list_services()、query_dict_data_list_from_cache_services() 分别复用数据库及缓存查询。 | [ruoyi-fastapi-backend/module_admin/service/dict_service.py](../ruoyi-fastapi-backend/module_admin/service/dict_service.py) |
| 参数配置 | ConfigService.query_config_list_from_cache_services() 读取配置缓存；初始化、变更与刷新由配置服务管理。 | [ruoyi-fastapi-backend/module_admin/service/config_service.py](../ruoyi-fastapi-backend/module_admin/service/config_service.py) |
| 公私有文件上传下载 | CommonService.upload_service()、download_managed_file_services() 统一登记、校验和下载；私有文件访问不绕过现有权限检查。 | [ruoyi-fastapi-backend/module_admin/service/common_service.py](../ruoyi-fastapi-backend/module_admin/service/common_service.py) |
| 业务附件引用与生命周期 | FileReferenceService.replace_business_file_references_services() 在调用方事务内替换引用；FileAclService、FileLifecycleService 复用 ACL 和回收/清理。 | [ruoyi-fastapi-backend/module_admin/service/file_business_service.py](../ruoyi-fastapi-backend/module_admin/service/file_business_service.py)、[ruoyi-fastapi-backend/module_admin/service/file_access_service.py](../ruoyi-fastapi-backend/module_admin/service/file_access_service.py)、[ruoyi-fastapi-backend/module_admin/service/file_service.py](../ruoyi-fastapi-backend/module_admin/service/file_service.py) |
| 日志队列与聚合 | LogQueueService、LogAggregatorService 承接日志写入与消费；接口侧使用统一日志装饰器，不另建审计管线。 | [ruoyi-fastapi-backend/module_admin/service/log_service.py](../ruoyi-fastapi-backend/module_admin/service/log_service.py) |

### 3. 身份中心

目录职责：module_identity 承载本地凭据复用与 OAuth/OIDC 协议、客户端、会话和身份安全事件；协议入口见 [ruoyi-fastapi-backend/module_identity/controller/token_controller.py](../ruoyi-fastapi-backend/module_identity/controller/token_controller.py)，交互前端接口见 [ruoyi-fastapi-frontend/vue3/web/src/api/authCenter.js](../ruoyi-fastapi-frontend/vue3/web/src/api/authCenter.js)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| 凭据与身份变更 | CredentialAuthenticationService 共享后台/OIDC 凭据检查但不签发令牌；IdentitySecurityEventService 统一身份安全事件处理。 | [ruoyi-fastapi-backend/module_identity/service/identity_service.py](../ruoyi-fastapi-backend/module_identity/service/identity_service.py) |
| 协议依赖与主体 | OidcClientDependency()、OidcAccessTokenDependency()、InteractionCsrfDependency() 服务于协议端点，不能当作后台 RBAC 替代品；OidcUserPrincipal、OAuthClientPrincipal、MachinePrincipal 区分主体。 | [ruoyi-fastapi-backend/module_identity/dependencies.py](../ruoyi-fastapi-backend/module_identity/dependencies.py)、[ruoyi-fastapi-backend/module_identity/security/principal.py](../ruoyi-fastapi-backend/module_identity/security/principal.py) |
| 令牌协议 | TokenService、IntrospectionService、RevocationService、UserInfoService 统一签发流程、内省、撤销及用户信息处理。 | [ruoyi-fastapi-backend/module_identity/service/token_service.py](../ruoyi-fastapi-backend/module_identity/service/token_service.py)、[ruoyi-fastapi-backend/module_identity/service/token_protocol_service.py](../ruoyi-fastapi-backend/module_identity/service/token_protocol_service.py) |
| 发现、会话与审计 | DiscoveryService 提供协议元数据；SsoSessionService、LogoutService 管理 SSO 会话/注销；AuditService 复用身份审计。 | [ruoyi-fastapi-backend/module_identity/service/discovery_service.py](../ruoyi-fastapi-backend/module_identity/service/discovery_service.py)、[ruoyi-fastapi-backend/module_identity/service/session_service.py](../ruoyi-fastapi-backend/module_identity/service/session_service.py)、[ruoyi-fastapi-backend/module_identity/service/audit_service.py](../ruoyi-fastapi-backend/module_identity/service/audit_service.py) |

### 4. 代码生成器

目录职责：module_generator 管理数据源表元数据、生成配置和代码产物；后端入口见 [ruoyi-fastapi-backend/module_generator/service/gen_service.py](../ruoyi-fastapi-backend/module_generator/service/gen_service.py)，Vue3 对接见 [ruoyi-fastapi-frontend/vue3/web/src/api/tool/gen.js](../ruoyi-fastapi-frontend/vue3/web/src/api/tool/gen.js)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| 表导入与同步 | GenTableService.import_gen_table_services()、sync_db_services() 复用元数据导入与生成配置同步，属于生成器管理流程。 | [ruoyi-fastapi-backend/module_generator/service/gen_service.py](../ruoyi-fastapi-backend/module_generator/service/gen_service.py) |
| 建表与产物生成 | GenTableService.create_table_services() 解析并校验 SQL 后写目标数据源；preview_code_services()、batch_gen_code_services() 提供预览与 ZIP，调用前须走管理权限和写操作保护。 | [ruoyi-fastapi-backend/module_generator/service/gen_service.py](../ruoyi-fastapi-backend/module_generator/service/gen_service.py)、[ruoyi-fastapi-backend/module_generator/dao/gen_dao.py](../ruoyi-fastapi-backend/module_generator/dao/gen_dao.py) |
| 类型与模板管线 | GenUtils、TemplateInitializer.init_jinja2()、TemplateUtils.prepare_context() 复用字段转换、树表/主子表上下文与模板装载；虽位于工具包，仍是生成器领域内部能力。 | [ruoyi-fastapi-backend/utils/gen_util.py](../ruoyi-fastapi-backend/utils/gen_util.py)、[ruoyi-fastapi-backend/utils/template_util.py](../ruoyi-fastapi-backend/utils/template_util.py) |

### 5. 任务调度

目录职责：config.scheduler 实现独立 Worker 调度运行时，module_task 放可调用业务任务，管理接口仍在系统管理；边界见 [ruoyi-fastapi-backend/config/scheduler/worker.py](../ruoyi-fastapi-backend/config/scheduler/worker.py)、[ruoyi-fastapi-backend/module_task/file_task.py](../ruoyi-fastapi-backend/module_task/file_task.py)、[ruoyi-fastapi-backend/module_admin/controller/job_controller.py](../ruoyi-fastapi-backend/module_admin/controller/job_controller.py)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| 配置管理与手动执行请求 | JobService 校验并持久化配置；execute_job_once_services() 先提交执行请求，再发唤醒，不在 Web 中执行业务任务。 | [ruoyi-fastapi-backend/module_admin/service/job_service.py](../ruoyi-fastapi-backend/module_admin/service/job_service.py) |
| 提交后的唤醒通知 | SchedulerCommandClient.request_scheduler_sync()、request_execution_dispatch() 发送最佳努力 Redis 唤醒；通知不是可靠队列，丢失由 Worker 扫描补偿。 | [ruoyi-fastapi-backend/config/scheduler/client.py](../ruoyi-fastapi-backend/config/scheduler/client.py)、[ruoyi-fastapi-backend/config/scheduler/synchronization.py](../ruoyi-fastapi-backend/config/scheduler/synchronization.py)、[ruoyi-fastapi-backend/config/scheduler/dispatcher.py](../ruoyi-fastapi-backend/config/scheduler/dispatcher.py) |
| 共用配置校验 | JobAdapter.normalize()、prepare()、validate_allowed_target() 复用默认值、参数与目标校验；管理入口调用目标受 JobConstant.JOB_WHITE_LIST 约束。 | [ruoyi-fastapi-backend/config/scheduler/job_adapter.py](../ruoyi-fastapi-backend/config/scheduler/job_adapter.py)、[ruoyi-fastapi-backend/common/constant.py](../ruoyi-fastapi-backend/common/constant.py) |
| Worker 装配与派发 | serve_worker()、SchedulerManager、SchedulerSynchronizer、SchedulerDispatcher 负责租约选主、同步与派发；业务模块不自行初始化调度器。 | [ruoyi-fastapi-backend/config/scheduler/worker.py](../ruoyi-fastapi-backend/config/scheduler/worker.py)、[ruoyi-fastapi-backend/config/scheduler/manager.py](../ruoyi-fastapi-backend/config/scheduler/manager.py)、[ruoyi-fastapi-backend/config/scheduler/synchronization.py](../ruoyi-fastapi-backend/config/scheduler/synchronization.py)、[ruoyi-fastapi-backend/config/scheduler/dispatcher.py](../ruoyi-fastapi-backend/config/scheduler/dispatcher.py) |
| 业务任务接入样例 | scan_retention_reminders()、purge_recycle_bin()、reconcile_file_storage() 展示异步任务调用现有文件服务；接入形式为可导入的函数及调用字符串。 | [ruoyi-fastapi-backend/module_task/file_task.py](../ruoyi-fastapi-backend/module_task/file_task.py)、[ruoyi-fastapi-backend/config/scheduler/job_adapter.py](../ruoyi-fastapi-backend/config/scheduler/job_adapter.py) |

### 6. 插件

目录职责：module_plugin 提供管理接口与 Web 门面，plugins.core 实现发现、契约、生命周期和运行时；入口见 [ruoyi-fastapi-backend/module_plugin/service/plugin_service.py](../ruoyi-fastapi-backend/module_plugin/service/plugin_service.py)、[ruoyi-fastapi-backend/plugins/core/runtime/application.py](../ruoyi-fastapi-backend/plugins/core/runtime/application.py)，Vue3 对接见 [ruoyi-fastapi-frontend/vue3/web/src/api/system/plugin.js](../ruoyi-fastapi-frontend/vue3/web/src/api/system/plugin.js)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| 发现、清单与注册表 | PluginScanner、PluginManifest、PluginRegistry 复用发现、声明校验及源码/数据库状态合并，不由业务自行扫描插件目录。 | [ruoyi-fastapi-backend/plugins/core/discovery/scanner.py](../ruoyi-fastapi-backend/plugins/core/discovery/scanner.py)、[ruoyi-fastapi-backend/plugins/core/manifest/schema.py](../ruoyi-fastapi-backend/plugins/core/manifest/schema.py)、[ruoyi-fastapi-backend/plugins/core/discovery/registry.py](../ruoyi-fastapi-backend/plugins/core/discovery/registry.py) |
| 插件显式扩展契约 | PluginDefinition 提供路由或 ASGI 工厂与模型注册入口；PluginHostContext、PluginRequestContext、PluginTaskContext 区分宿主、请求、后台任务身份。 | [ruoyi-fastapi-backend/plugins/core/sdk/definition.py](../ruoyi-fastapi-backend/plugins/core/sdk/definition.py)、[ruoyi-fastapi-backend/plugins/core/sdk/context.py](../ruoyi-fastapi-backend/plugins/core/sdk/context.py) |
| 权限、事务与宿主服务 | PluginRequestContext.require_permission()、transaction() 复用权限/显式事务；build_host_services() 注入版本化用户资料、字典和插件命名空间缓存，非任意服务执行器或不可信代码沙箱。 | [ruoyi-fastapi-backend/plugins/core/sdk/context.py](../ruoyi-fastapi-backend/plugins/core/sdk/context.py)、[ruoyi-fastapi-backend/plugins/core/runtime/host_services.py](../ruoyi-fastapi-backend/plugins/core/runtime/host_services.py) |
| 管理与应用接入门面 | get_plugin_runtime_service()、get_plugin_operation_service() 复用管理运行时；PluginApplicationRuntime 隔离应用装配与插件启动/关闭细节。 | [ruoyi-fastapi-backend/module_plugin/service/plugin_service.py](../ruoyi-fastapi-backend/module_plugin/service/plugin_service.py)、[ruoyi-fastapi-backend/plugins/core/runtime/application.py](../ruoyi-fastapi-backend/plugins/core/runtime/application.py) |

### 7. CLI

目录职责：cli 提供统一 Typer 命令、运行上下文、输出、保护与交互扩展；安装入口和装配分别见 [ruoyi-fastapi-backend/pyproject.toml](../ruoyi-fastapi-backend/pyproject.toml#L11-L12)、[ruoyi-fastapi-backend/cli/core/app_builder.py](../ruoyi-fastapi-backend/cli/core/app_builder.py#L296)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| 根命令与扩展装配 | CliMainRunner、CliApplicationBuilder 统一命令组及补全、向导、TUI 注册；新命令接入既有注册器，不另建启动入口。 | [ruoyi-fastapi-backend/cli/main.py](../ruoyi-fastapi-backend/cli/main.py)、[ruoyi-fastapi-backend/cli/core/app_builder.py](../ruoyi-fastapi-backend/cli/core/app_builder.py) |
| 上下文与危险命令保护 | CliContextFactory.build_readonly()、build_dangerous()；DangerousCommandGuardService 统一生产环境保护和确认规则，仅作用于接入该机制的命令。 | [ruoyi-fastapi-backend/cli/core/context_factory.py](../ruoyi-fastapi-backend/cli/core/context_factory.py)、[ruoyi-fastapi-backend/cli/guards.py](../ruoyi-fastapi-backend/cli/guards.py) |
| 异步执行与标准输出 | CliExecutionService、CommandResult、OutputRenderer 统一协程执行、文本/JSON 结果和退出码。 | [ruoyi-fastapi-backend/cli/core/execution.py](../ruoyi-fastapi-backend/cli/core/execution.py)、[ruoyi-fastapi-backend/cli/output.py](../ruoyi-fastapi-backend/cli/output.py) |
| 领域依赖网关 | GenInfrastructureGateway 展示 CLI 延迟获取现有领域服务的方式；只供命令运行时编排，不作为 HTTP 业务服务层。 | [ruoyi-fastapi-backend/cli/runtime/gen/gateway.py](../ruoyi-fastapi-backend/cli/runtime/gen/gateway.py) |

### 8. 应用装配

目录职责：后端入口、应用工厂及子应用负责组合既有机制，Vue3 入口负责页面框架装配；来源为 [ruoyi-fastapi-backend/app.py](../ruoyi-fastapi-backend/app.py)、[ruoyi-fastapi-backend/server.py](../ruoyi-fastapi-backend/server.py)、[ruoyi-fastapi-frontend/vue3/web/src/main.js](../ruoyi-fastapi-frontend/vue3/web/src/main.js)。

| 能力 | 可复用入口与边界 | 所在文件 |
|---|---|---|
| FastAPI 工厂与生命周期 | create_app() 组合路由、子应用、中间件、异常和插件；lifespan() 管理数据库、Redis、OIDC、插件和 Web 后台资源，调度 Worker 单独装配。 | [ruoyi-fastapi-backend/server.py](../ruoyi-fastapi-backend/server.py)、[ruoyi-fastapi-backend/config/scheduler/worker.py](../ruoyi-fastapi-backend/config/scheduler/worker.py) |
| 中间件与子应用注册 | handle_middleware()、handle_sub_applications() 统一挂载；扩展从既有注册点接入，不在各业务控制器重复装配。 | [ruoyi-fastapi-backend/middlewares/handle.py](../ruoyi-fastapi-backend/middlewares/handle.py)、[ruoyi-fastapi-backend/sub_applications/handle.py](../ruoyi-fastapi-backend/sub_applications/handle.py) |
| Vue3 框架与权限路由 | 入口集中安装 Vue、Element Plus、状态、路由、指令与全局组件；usePermissionStore 获取后台菜单并装载动态路由。 | [ruoyi-fastapi-frontend/vue3/web/src/main.js](../ruoyi-fastapi-frontend/vue3/web/src/main.js)、[ruoyi-fastapi-frontend/vue3/web/src/store/modules/permission.js](../ruoyi-fastapi-frontend/vue3/web/src/store/modules/permission.js) |

### 边界差异与待确认事项

以下事实已由源码确认；待确认的是规范口径及后续处理，本次仅记录，不修改底座、业务规则或数据库兼容实现。

| 编号 | 已确认的事实与证据 | 待确认决策 |
|---|---|---|
| D1【待确认】 | [AGENTS.md「目录与权限」](../AGENTS.md#目录与权限) 要求底座不反向依赖业务，但认证依赖调用管理登录服务、身份中心导入管理用户模型、调度核心导入管理 DAO、工具导入生成器 VO、插件宿主服务调用管理服务、CLI 网关延迟导入生成器服务；分别见 [ruoyi-fastapi-backend/common/aspect/pre_auth.py](../ruoyi-fastapi-backend/common/aspect/pre_auth.py#L12-L13)、[ruoyi-fastapi-backend/module_identity/service/identity_service.py](../ruoyi-fastapi-backend/module_identity/service/identity_service.py#L15-L18)、[ruoyi-fastapi-backend/config/scheduler/synchronization.py](../ruoyi-fastapi-backend/config/scheduler/synchronization.py#L7-L8)、[ruoyi-fastapi-backend/utils/gen_util.py](../ruoyi-fastapi-backend/utils/gen_util.py#L5)、[ruoyi-fastapi-backend/plugins/core/runtime/host_services.py](../ruoyi-fastapi-backend/plugins/core/runtime/host_services.py)、[ruoyi-fastapi-backend/cli/runtime/gen/gateway.py](../ruoyi-fastapi-backend/cli/runtime/gen/gateway.py)。 | 哪些属于允许的宿主/装配依赖例外，哪些应另行重划边界；不能据当前目录名宣称已满足单向依赖。 |
| D2【待确认】 | [AGENTS.md「项目概述」](../AGENTS.md#项目概述) 规定仅 PostgreSQL；源码仍有 MySQL 驱动适配、生成器元数据适配及插件数据库兼容声明，分别见 [ruoyi-fastapi-backend/config/database.py](../ruoyi-fastapi-backend/config/database.py#L156-L177)、[ruoyi-fastapi-backend/module_generator/dao/gen_dao.py](../ruoyi-fastapi-backend/module_generator/dao/gen_dao.py#L39-L128)、[ruoyi-fastapi-backend/plugins/core/manifest/schema.py](../ruoyi-fastapi-backend/plugins/core/manifest/schema.py#L478-L489)。 | 是否清理旧兼容分支，或明确“仅 PostgreSQL”是本项目使用范围；本文件不据兼容代码将 MySQL 列为项目支持目标。 |

## 新增一个标准业务模块的步骤清单

本清单从现有 post（岗位）模块归纳，路径以仓库根目录为基准；它是分层样板，不是要求把新业务放进系统管理。新增业务模块须先按 [AGENTS.md](../AGENTS.md) 提交书面方案并获确认；下文只复用底座入口，不授权修改底座或引入新依赖。

- **先建立后端分层文件。** 岗位按控制器 → 服务 → DAO → DO 分工，VO 承接接口与层间数据；新业务使用以 module_ 开头、以业务名结尾的一级模块目录，采用同样的控制器、服务、DAO、实体 DO／VO 分层，不把业务规则写进控制器或 DAO。
  路径示例：[ruoyi-fastapi-backend/module_admin/controller/post_controller.py](../ruoyi-fastapi-backend/module_admin/controller/post_controller.py)、[ruoyi-fastapi-backend/module_admin/service/post_service.py](../ruoyi-fastapi-backend/module_admin/service/post_service.py)、[ruoyi-fastapi-backend/module_admin/dao/post_dao.py](../ruoyi-fastapi-backend/module_admin/dao/post_dao.py)、[ruoyi-fastapi-backend/module_admin/entity/do/post_do.py](../ruoyi-fastapi-backend/module_admin/entity/do/post_do.py)、[ruoyi-fastapi-backend/module_admin/entity/vo/post_vo.py](../ruoyi-fastapi-backend/module_admin/entity/vo/post_vo.py)。
- **定义 ORM 表及关联模型。** 岗位的 SysPost(AuditTimeMixin, Base) 映射 sys_post，主键 post_id，编码／名称长度为 64／50，状态为 0 正常、1 停用；时间字段复用 AuditTimeMixin，用户岗位关系由 SysUserPost 映射 sys_user_post，不能漏掉相关模型及 DAO 的导入。
  路径示例：[ruoyi-fastapi-backend/module_admin/entity/do/post_do.py](../ruoyi-fastapi-backend/module_admin/entity/do/post_do.py)、[ruoyi-fastapi-backend/module_admin/entity/do/user_do.py](../ruoyi-fastapi-backend/module_admin/entity/do/user_do.py)、[ruoyi-fastapi-backend/module_admin/dao/post_dao.py](../ruoyi-fastapi-backend/module_admin/dao/post_dao.py)、[ruoyi-fastapi-backend/common/mixin.py](../ruoyi-fastapi-backend/common/mixin.py)。
- **区分首次建表、初始化数据与已有库结构变更。** 岗位 DO 经控制器 → 服务 → DAO 导入后进入 Base.metadata；Web 启动由 _initialize_application_runtime() 调用 init_create_table(stage='platform')，执行 Base.metadata.create_all。PostgreSQL 完整初始化 SQL 另含岗位建表／种子数据，Compose 将其挂到数据库初始化目录；这不是已有库的增量迁移脚本，包含 drop table，不能当作升级脚本重跑。现有 Alembic 入口存在但没有版本目录／迁移基线；【待确认：新业务表及已有库结构变更采用 PostgreSQL SQL 脚本还是 Alembic，迁移基线与交付流程未定】，决策确定前不新增迁移文件、不补版本目录。
  路径示例：[ruoyi-fastapi-backend/module_admin/entity/do/post_do.py](../ruoyi-fastapi-backend/module_admin/entity/do/post_do.py)、[ruoyi-fastapi-backend/server.py](../ruoyi-fastapi-backend/server.py)、[ruoyi-fastapi-backend/config/lifecycle.py](../ruoyi-fastapi-backend/config/lifecycle.py)、[ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql](../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql#L116-L148)（岗位表）、[ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql](../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql#L551-L565)（用户岗位关联表）、[docker-compose.pg.yml](../docker-compose.pg.yml#L69-L82)、[ruoyi-fastapi-backend/alembic/env.py](../ruoyi-fastapi-backend/alembic/env.py)、[AGENTS.md](../AGENTS.md)。
- **定义 VO 并接上入参校验。** 岗位使用 PostModel、PostQueryModel、PostPageQueryModel、DeletePostModel；alias_generator=to_camel 对齐前端字段，from_attributes=True 支持 ORM 转换，时间用 ApiUtcDateTime，分页默认 1／10，批量删除接收逗号分隔的 postIds；编码、名称、排序的 validate_fields() 由新增端点的 @ValidateFields(validate_model='add_post')、编辑端点的 @ValidateFields(validate_model='edit_post') 接入。
  路径示例：[ruoyi-fastapi-backend/module_admin/entity/vo/post_vo.py](../ruoyi-fastapi-backend/module_admin/entity/vo/post_vo.py)、[ruoyi-fastapi-backend/module_admin/controller/post_controller.py](../ruoyi-fastapi-backend/module_admin/controller/post_controller.py)、[ruoyi-fastapi-backend/common/types.py](../ruoyi-fastapi-backend/common/types.py)。
- **实现 DAO，只做异步数据访问。** 岗位按编码／名称模糊匹配、状态精确匹配并按 post_sort 排序，列表调用 PageUtil.paginate(db, query, page_num, page_size, is_page)，同一查询支持分页与全量导出；新增 add()／flush()，编辑与删除执行 SQLAlchemy 语句，关联计数查询 SysUserPost，提交事务留给服务。
  路径示例：[ruoyi-fastapi-backend/module_admin/dao/post_dao.py](../ruoyi-fastapi-backend/module_admin/dao/post_dao.py)、[ruoyi-fastapi-backend/utils/page_util.py](../ruoyi-fastapi-backend/utils/page_util.py)。
- **在服务层落实业务规则与事务。** 岗位新增／编辑检查名称和编码唯一性，编辑排除自身并检查岗位存在；批量删除先查岗位的用户关联，已分配则拒删，整批一次 commit()、异常 rollback()；详情转为 PostModel，增删改返回 CrudResponseModel，导出维护驼峰字段到中文表头的映射并复用 ExcelUtil。
  路径示例：[ruoyi-fastapi-backend/module_admin/service/post_service.py](../ruoyi-fastapi-backend/module_admin/service/post_service.py)、[ruoyi-fastapi-backend/module_admin/dao/post_dao.py](../ruoyi-fastapi-backend/module_admin/dao/post_dao.py)、[ruoyi-fastapi-backend/common/vo.py](../ruoyi-fastapi-backend/common/vo.py)、[ruoyi-fastapi-backend/utils/excel_util.py](../ruoyi-fastapi-backend/utils/excel_util.py)。
- **实现控制器，并逐接口声明权限。** 岗位路由统一加 PreAuthDependency()，端点声明如 dependencies=[UserInterfaceAuthDependency('system:post:list')]；六个相对端点及其权限为 GET /list → system:post:list，POST '' → system:post:add，PUT '' → system:post:edit，DELETE /{post_ids} → system:post:remove，GET /{post_id} → system:post:query，POST /export → system:post:export；注入 DBSessionDependency()／CurrentUserDependency()，新增设置 create_by／update_by、编辑设置 update_by，统一用 ResponseUtil 返回分页／详情／操作结果，写操作及导出使用 @Log。
  路径示例：[ruoyi-fastapi-backend/module_admin/controller/post_controller.py](../ruoyi-fastapi-backend/module_admin/controller/post_controller.py)、[ruoyi-fastapi-backend/common/aspect/interface_auth.py](../ruoyi-fastapi-backend/common/aspect/interface_auth.py)、[ruoyi-fastapi-backend/common/aspect/db_session.py](../ruoyi-fastapi-backend/common/aspect/db_session.py)、[ruoyi-fastapi-backend/utils/response_util.py](../ruoyi-fastapi-backend/utils/response_util.py)。
- **按现有自动发现规则接入后端路由，不手工追加注册表。** 岗位在控制器模块级定义 post_controller = APIRouterPro(prefix='/system/post', order_num=7, tags=['系统管理-岗位管理'], dependencies=[PreAuthDependency()])；既有 create_app() 已调用 auto_register_routers(app)，注册器扫描后端根目录下一层模块的控制器文件（排除文件名以下划线开头的文件），导入后收集路由实例，APIRouterPro.auto_register 须为 True（默认值），按 order_num 排序后执行 app.include_router(router=router, dependencies=dependencies)；仅在约定位置新增控制器即可，不改应用入口。
  路径示例：[ruoyi-fastapi-backend/module_admin/controller/post_controller.py](../ruoyi-fastapi-backend/module_admin/controller/post_controller.py)、[ruoyi-fastapi-backend/server.py](../ruoyi-fastapi-backend/server.py)、[ruoyi-fastapi-backend/common/router.py](../ruoyi-fastapi-backend/common/router.py)。
- **配置 PostgreSQL 菜单、按钮权限和角色授权。** 岗位菜单 menu_id=104、parent_id=1（系统管理）、path='post'、component='system/post/index'、menu_type='C'、perms='system:post:list'；按钮 1020～1024 均挂到 104、类型 F，权限依次为 system:post:query、system:post:add、system:post:edit、system:post:remove、system:post:export；普通角色 2 的 sys_role_menu 同时授权菜单和五个按钮。新模块须换成自己的菜单 ID／路径／权限，并通过现有角色菜单能力授权，不能照抄岗位编号；岗位示例已在 PostgreSQL 文件中，无需引用或修改 MySQL 历史残留（清理范围仍为 backlog D-02）。
  路径示例：[ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql](../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql#L248-L258)（目录与岗位菜单）、[ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql](../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql#L310-L315)（岗位按钮）、[ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql](../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql#L435)（普通角色岗位菜单授权）、[ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql](../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql#L474-L478)（普通角色岗位按钮授权）、[ruoyi-fastapi-backend/module_admin/service/role_service.py](../ruoyi-fastapi-backend/module_admin/service/role_service.py)。
- **添加 PC 前端 API，复用统一请求层。** 岗位的 listPost()／getPost()／addPost()／updatePost()／delPost() 分别对接列表 GET、详情 GET、新增 POST、编辑 PUT、删除 DELETE，地址均与后端 /system/post 前缀一致，查询用 params、写入用 data；不另建 Axios 实例。导出不在岗位 API 文件中，而由页面的 handleExport() 调用全局 proxy.download()，传入 system/post/export、查询参数和下载文件名，对应后端 POST 表单参数与流式响应。
  路径示例：[ruoyi-fastapi-frontend/vue3/web/src/api/system/post.js](../ruoyi-fastapi-frontend/vue3/web/src/api/system/post.js)、[ruoyi-fastapi-frontend/vue3/web/src/views/system/post/index.vue](../ruoyi-fastapi-frontend/vue3/web/src/views/system/post/index.vue)、[ruoyi-fastapi-frontend/vue3/web/src/utils/request.js](../ruoyi-fastapi-frontend/vue3/web/src/utils/request.js#L225-L246)、[ruoyi-fastapi-backend/module_admin/controller/post_controller.py](../ruoyi-fastapi-backend/module_admin/controller/post_controller.py)。
- **实现页面、表单与操作权限指令。** 岗位页面用 postCode／postName／status 查询，读取 rows／total 并绑定全局分页组件；搜索先将 pageNum 归 1，重置表单后重查，编辑先取 response.data 详情，批量删除传所选 ID；复用 proxy.useDict('sys_normal_disable')、dict-tag、parseTime()，新增／编辑／删除／导出按钮分别写 v-hasPermi="['system:post:add']"、v-hasPermi="['system:post:edit']"、v-hasPermi="['system:post:remove']"、v-hasPermi="['system:post:export']"，前端隐藏不能替代后端鉴权。
  路径示例：[ruoyi-fastapi-frontend/vue3/web/src/views/system/post/index.vue](../ruoyi-fastapi-frontend/vue3/web/src/views/system/post/index.vue)、[ruoyi-fastapi-frontend/vue3/web/src/directive/permission/hasPermi.js](../ruoyi-fastapi-frontend/vue3/web/src/directive/permission/hasPermi.js)、[ruoyi-fastapi-frontend/vue3/web/src/utils/dict.js](../ruoyi-fastapi-frontend/vue3/web/src/utils/dict.js)、[ruoyi-fastapi-frontend/vue3/web/src/main.js](../ruoyi-fastapi-frontend/vue3/web/src/main.js)。
- **让菜单生成前端动态路由，不为普通岗位页重复写静态路由。** GET /getRouters 从用户角色菜单生成 M／C 路由（按钮 F 不生成页面），权限 store 的 generateRoutes()／filterAsyncRouter()／loadView() 将 component='system/post/index' 匹配到岗位页面；岗位未在静态 dynamicRoutes 中注册，新增同类普通菜单应同步菜单记录与页面组件路径，复用既有路由守卫／store，而不是修改它们。
  路径示例：[ruoyi-fastapi-frontend/vue3/web/src/views/system/post/index.vue](../ruoyi-fastapi-frontend/vue3/web/src/views/system/post/index.vue)、[ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql](../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql#L258)、[ruoyi-fastapi-backend/module_admin/controller/login_controller.py](../ruoyi-fastapi-backend/module_admin/controller/login_controller.py)、[ruoyi-fastapi-backend/module_admin/service/login_service.py](../ruoyi-fastapi-backend/module_admin/service/login_service.py)、[ruoyi-fastapi-frontend/vue3/web/src/api/menu.js](../ruoyi-fastapi-frontend/vue3/web/src/api/menu.js)、[ruoyi-fastapi-frontend/vue3/web/src/store/modules/permission.js](../ruoyi-fastapi-frontend/vue3/web/src/store/modules/permission.js)、[ruoyi-fastapi-frontend/vue3/web/src/router/index.js](../ruoyi-fastapi-frontend/vue3/web/src/router/index.js)。
- **在后端测试区补单元／服务与接口契约测试。** 岗位目前没有专用后端测试，不将邻近用例冒充岗位覆盖；可参考用户服务用 AsyncMock／monkeypatch 检查岗位关联及事务调用、任务控制器用 TestClient 检查入参、OAuth 控制器测试检查路由方法／权限／登录依赖。新增业务至少覆盖 VO 校验、服务唯一性与关联限制、提交／回滚、分页响应和各接口权限，测试放在后端测试区对应模块／层级。
  路径示例：[ruoyi-fastapi-backend/module_admin/service/post_service.py](../ruoyi-fastapi-backend/module_admin/service/post_service.py)（被测样板）、[ruoyi-fastapi-backend/tests/module_admin/service/test_user_service.py](../ruoyi-fastapi-backend/tests/module_admin/service/test_user_service.py)、[ruoyi-fastapi-backend/tests/module_admin/controller/test_job_controller.py](../ruoyi-fastapi-backend/tests/module_admin/controller/test_job_controller.py)、[ruoyi-fastapi-backend/tests/module_identity/controllers/test_oauth_resource_controller.py](../ruoyi-fastapi-backend/tests/module_identity/controllers/test_oauth_resource_controller.py)。
- **在浏览器 E2E 区补真实页面闭环并同步页面目录。** 岗位专用 test_post_management_page() 已覆盖新增、名称／编码查询、编辑备注、详情持久化核验、重置、删除及 finally 清理；复用 BrowserHarness／SystemPage，新增普通管理菜单还要在 MENU_PAGES 中登记路由、标题、内容和首屏接口，既有通用测试会核对服务端菜单集合、页面首屏和未登录跳转，不能只断言页面标题。
  路径示例：[ruoyi-fastapi-test/system/test_post_management.py](../ruoyi-fastapi-test/system/test_post_management.py)、[ruoyi-fastapi-test/system/page.py](../ruoyi-fastapi-test/system/page.py)、[ruoyi-fastapi-test/common/browser_harness.py](../ruoyi-fastapi-test/common/browser_harness.py)、[ruoyi-fastapi-test/common/page_catalog.py](../ruoyi-fastapi-test/common/page_catalog.py)、[ruoyi-fastapi-test/test_pages.py](../ruoyi-fastapi-test/test_pages.py)。
- **提交前执行已存在的检查入口并记录结果。** 后端工作目录执行 ruff check .，按 AGENTS 要求日常跑改动模块的 pytest、合并前跑全量；【待确认：改动模块／全量 pytest 及岗位浏览器 E2E 的精确命令，AGENTS 只写测试范围，后端 pyproject 没有测试命令入口】，不补造命令。PC 前端工作目录执行包内脚本 pnpm run format:check、pnpm run test、pnpm run build:prod（包管理器声明为 pnpm）；格式检查／现有测试／构建各有用途，不能称作 lint，且现有前端测试脚本不含岗位用例；【待确认：前端 lint 命令，AGENTS 仍为待补且包内无 lint 脚本】。
  路径示例：[ruoyi-fastapi-backend/module_admin/controller/post_controller.py](../ruoyi-fastapi-backend/module_admin/controller/post_controller.py)、[ruoyi-fastapi-test/system/test_post_management.py](../ruoyi-fastapi-test/system/test_post_management.py)、[AGENTS.md「命令」](../AGENTS.md#命令)、[ruoyi-fastapi-backend/pyproject.toml](../ruoyi-fastapi-backend/pyproject.toml#L11-L21)、[ruoyi-fastapi-frontend/vue3/web/package.json](../ruoyi-fastapi-frontend/vue3/web/package.json)。

### 容易漏的地方

- **自动发现有目录深度和实例条件。** 岗位控制器位于一级模块的控制器目录，DAO 显式导入 SysPost／SysUserPost；只放一个 DO 文件不等于运行时已加载模型，控制器放进更深子目录或把 auto_register 设为 False 也不会走现有自动注册。见 [ruoyi-fastapi-backend/module_admin/controller/post_controller.py](../ruoyi-fastapi-backend/module_admin/controller/post_controller.py)、[ruoyi-fastapi-backend/module_admin/dao/post_dao.py](../ruoyi-fastapi-backend/module_admin/dao/post_dao.py)、[ruoyi-fastapi-backend/common/router.py](../ruoyi-fastapi-backend/common/router.py)。
- **编辑需要详情权限，菜单和按钮授权是两回事。** 岗位的 handleUpdate() 先调用 getPost()，后端详情要求 system:post:query，仅给 edit 会在打开编辑弹窗时被拒；普通角色的岗位菜单和五个按钮均分别配置授权，不能只给菜单 list。见 [ruoyi-fastapi-frontend/vue3/web/src/views/system/post/index.vue](../ruoyi-fastapi-frontend/vue3/web/src/views/system/post/index.vue)、[ruoyi-fastapi-backend/module_admin/controller/post_controller.py](../ruoyi-fastapi-backend/module_admin/controller/post_controller.py)、[ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql](../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql#L474-L478)。
- **组件字符串必须和页面位置精确对应。** 岗位菜单声明 system/post/index，loadView() 按页面相对路径去掉扩展名后匹配，普通页面未匹配时返回 undefined，不会自动补页面或靠静态路由兜底。见 [ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql](../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql#L258)、[ruoyi-fastapi-frontend/vue3/web/src/store/modules/permission.js](../ruoyi-fastapi-frontend/vue3/web/src/store/modules/permission.js)、[ruoyi-fastapi-frontend/vue3/web/src/views/system/post/index.vue](../ruoyi-fastapi-frontend/vue3/web/src/views/system/post/index.vue)。
- **岗位变更会影响用户视图缓存与删除限制。** 岗位新增／编辑／删除均使用 ApiCacheEvict(namespaces=ApiGroup.POST_MUTATION)，该分组包含岗位列表／详情及用户详情／个人资料；服务删除前查询 sys_user_post，已分配不能删除，不可只删除岗位表记录或只清岗位列表缓存。分组位于底座，接新业务时只复用，确需扩展须先获方案确认。见 [ruoyi-fastapi-backend/module_admin/controller/post_controller.py](../ruoyi-fastapi-backend/module_admin/controller/post_controller.py)、[ruoyi-fastapi-backend/common/constant.py](../ruoyi-fastapi-backend/common/constant.py#L637-L642)、[ruoyi-fastapi-backend/module_admin/service/post_service.py](../ruoyi-fastapi-backend/module_admin/service/post_service.py)、[ruoyi-fastapi-backend/module_admin/dao/post_dao.py](../ruoyi-fastapi-backend/module_admin/dao/post_dao.py)。
- **审计时间不是直接照前端表单写入。** 新增 DAO 和编辑服务／DAO 排除 create_time／update_time，时间由 AuditTimeMixin 的 UTC 默认值／更新钩子维护，操作者由控制器从当前用户设置；增加字段时也要同步 VO、页面和导出映射。见 [ruoyi-fastapi-backend/module_admin/dao/post_dao.py](../ruoyi-fastapi-backend/module_admin/dao/post_dao.py)、[ruoyi-fastapi-backend/module_admin/service/post_service.py](../ruoyi-fastapi-backend/module_admin/service/post_service.py)、[ruoyi-fastapi-backend/common/mixin.py](../ruoyi-fastapi-backend/common/mixin.py)、[ruoyi-fastapi-frontend/vue3/web/src/views/system/post/index.vue](../ruoyi-fastapi-frontend/vue3/web/src/views/system/post/index.vue)。
- **VO 有日期范围不代表 DAO 已实现日期筛选。** 岗位查询 VO 定义 begin_time／end_time，但岗位 DAO 实际只筛编码、名称和状态；不能把该样板描述成已支持日期范围查询。名称／编码唯一性也只在服务校验，DO 与 PostgreSQL 建表段未定义对应 UNIQUE 约束。见 [ruoyi-fastapi-backend/module_admin/entity/vo/post_vo.py](../ruoyi-fastapi-backend/module_admin/entity/vo/post_vo.py)、[ruoyi-fastapi-backend/module_admin/dao/post_dao.py](../ruoyi-fastapi-backend/module_admin/dao/post_dao.py)、[ruoyi-fastapi-backend/module_admin/service/post_service.py](../ruoyi-fastapi-backend/module_admin/service/post_service.py)、[ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql](../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql#L116-L138)。
- **导出不是列表 GET，也不是分页 JSON。** 岗位页面下载走 POST 表单编码，后端以 Form() 接收筛选、is_page=False 查全量并流式返回 Excel，且单独要求 system:post:export、配置导出限流与操作日志；改为 GET／JSON 或照分页接口处理会断开这条链路。见 [ruoyi-fastapi-frontend/vue3/web/src/views/system/post/index.vue](../ruoyi-fastapi-frontend/vue3/web/src/views/system/post/index.vue)、[ruoyi-fastapi-frontend/vue3/web/src/utils/request.js](../ruoyi-fastapi-frontend/vue3/web/src/utils/request.js#L225-L246)、[ruoyi-fastapi-backend/module_admin/controller/post_controller.py](../ruoyi-fastapi-backend/module_admin/controller/post_controller.py)。
- **新增菜单须同步 E2E 页面目录。** 岗位已在 MENU_PAGES 登记；test_every_builtin_menu_has_a_page_case() 对服务端内置菜单路径集合做严格相等断言，新增同类菜单却不加目录用例会使完整 E2E 失败，岗位 CRUD 用例也不能替代该目录检查。见 [ruoyi-fastapi-test/common/page_catalog.py](../ruoyi-fastapi-test/common/page_catalog.py#L16-L20)、[ruoyi-fastapi-test/test_pages.py](../ruoyi-fastapi-test/test_pages.py)、[ruoyi-fastapi-test/system/test_post_management.py](../ruoyi-fastapi-test/system/test_post_management.py)。

## 启动命令与定时任务

本节只整理 PostgreSQL 部署路径，依据文档、CI 与当前源码，不代表服务已经启动或命令已经验证。业务后台任务写在 module_task 包中，由独立 Worker 执行，**不自行另起调度器、线程调度或常驻循环**；目录权限与新增功能的确认流程分别见 [AGENTS.md「目录与权限」](../AGENTS.md#目录与权限)、[AGENTS.md「何时走 OpenSpec」](../AGENTS.md#何时走-openspec)。

### 启动命令与环境

#### 运行前准备

- **Python 与虚拟环境。** [ruoyi-fastapi-backend/docs/cli_usage.md](../ruoyi-fastapi-backend/docs/cli_usage.md) 要求 Python 3.10–3.14、先进入后端根目录并创建／激活虚拟环境；已有环境可以复用，不要求固定名称。后端 CI 覆盖相同版本范围；[ruoyi-fastapi-backend/pyproject.toml](../ruoyi-fastapi-backend/pyproject.toml) 声明最低 Python 3.10，并提供 `ruoyi = "cli.main:main"` 控制台入口。下列命令原样来自 CLI 文档，每个新终端都须激活同一环境。

  ```powershell
  # 工作目录：C:\Projects\MDM\ruoyi-fastapi-backend；创建环境
  python -m venv .venv
  # 工作目录：C:\Projects\MDM\ruoyi-fastapi-backend；激活环境
  .\.venv\Scripts\Activate.ps1
  # 工作目录：C:\Projects\MDM\ruoyi-fastapi-backend；安装 PostgreSQL 运行依赖
  python -m pip install -r requirements-pg.txt
  ```

  [ruoyi-fastapi-backend/requirements-pg.txt](../ruoyi-fastapi-backend/requirements-pg.txt) 已包含项目自身安装项 `.`，无需再额外安装项目才能获得 CLI；安装依赖与运行命令应使用同一个虚拟环境。
- **配置文件选择。** `--env=dev` 选择 [ruoyi-fastapi-backend/.env.dev](../ruoyi-fastapi-backend/.env.dev)，`--env=prod` 选择 [ruoyi-fastapi-backend/.env.prod](../ruoyi-fastapi-backend/.env.prod)，`--env=dockerpg` 选择 [ruoyi-fastapi-backend/.env.dockerpg](../ruoyi-fastapi-backend/.env.dockerpg)。选择逻辑、未指定时默认 `dev` 及本地覆盖加载顺序见 [ruoyi-fastapi-backend/config/env.py](../ruoyi-fastapi-backend/config/env.py#L758-L792)。配置优先级为 **外部环境变量 > 对应环境的本地覆盖文件 > 共享环境文件**；`--env` 选择文件，实际应用环境还要看加载后的 `APP_ENV`，不能把两者混为一谈。
- **本机 PostgreSQL。** 按 [ruoyi-fastapi-backend/docs/local_postgresql.md](../ruoyi-fastapi-backend/docs/local_postgresql.md)，将本机 PostgreSQL 的 `DB_SOURCES` 放入 [ruoyi-fastapi-backend/.env.dev.local](../ruoyi-fastapi-backend/.env.dev.local)，启动参数仍为 `--env=dev`；本地覆盖只改数据库时，Redis 等配置继续沿用共享开发配置。该文件由 [.gitignore](../.gitignore#L110) 排除，不提交或复制其中的凭据。仅指定 `--env=dev` 不等于已经完成 PostgreSQL 连接配置；配置连接也不会创建数据库、表或种子数据。
- **依赖与就绪。** PostgreSQL、Redis 必须可用，Web／CLI／Worker 使用同一部署的数据库、Redis、任务代码和依赖。启动调度前须已有 `sys_job`、`sys_job_sync`、`sys_job_execution`、`sys_job_log` 等相关表；Worker 不建表、不升级表。PostgreSQL 初始化入口是 [ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql](../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql)，它包含 `drop table`，不是已有库可重跑的升级脚本；已有库交付流程见本节 R2。
- **文件与调度命名空间。** 文件任务与 Web 必须访问同一存储；本机两进程均在后端根目录运行，容器共用挂载到 `/app/vf_admin` 的存储。独立部署不得共用 `SCHEDULER_KEY_PREFIX`；同一部署的 Web／CLI／Worker 必须保持其一致。来源：[ruoyi-fastapi-backend/docs/scheduler_worker.md](../ruoyi-fastapi-backend/docs/scheduler_worker.md)、[docker-compose.pg.yml](../docker-compose.pg.yml)。

#### Web 与 Worker 分开启动

Web 命令来源：[ruoyi-fastapi-backend/docs/cli_usage.md](../ruoyi-fastapi-backend/docs/cli_usage.md)、[ruoyi-fastapi-backend/docs/local_postgresql.md](../ruoyi-fastapi-backend/docs/local_postgresql.md)；原始应用入口及工厂见 [ruoyi-fastapi-backend/app.py](../ruoyi-fastapi-backend/app.py)、[ruoyi-fastapi-backend/server.py](../ruoyi-fastapi-backend/server.py)。

```powershell
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-backend；终端一，已激活虚拟环境
ruoyi app run --env=dev
```

Worker 命令来源：[ruoyi-fastapi-backend/docs/scheduler_worker.md](../ruoyi-fastapi-backend/docs/scheduler_worker.md)、[ruoyi-fastapi-backend/docs/cli_usage.md](../ruoyi-fastapi-backend/docs/cli_usage.md)；另开终端，激活相同环境，使用相同配置。

```powershell
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-backend；终端二，已激活同一虚拟环境
ruoyi job worker --env=dev
```

两条命令均接管前台进程，不使用普通 CLI 的 `--output` 参数。Web 不初始化、选主或关闭调度器；停止 Web 不等于停止 Worker。Worker 只有取得调度租约、完成初次数据库读取与同步后才可调度，进程存活或 Web HTTP 可用都不能代替这一就绪条件。

PostgreSQL 容器入口分别由 [ruoyi-fastapi-backend/Dockerfile.pg](../ruoyi-fastapi-backend/Dockerfile.pg) 和 [docker-compose.pg.yml](../docker-compose.pg.yml) 定义。以下是入口参数的 PowerShell 表示，**不是要求在 Windows 宿主机进入 `/app`，也不是要求容器安装 PowerShell**；实际由容器分别启动两个进程。

```powershell
# 工作目录：/app（ruoyi-backend-pg 容器）；Dockerfile 的 Web 入口
ruoyi app run --env=dockerpg
# 工作目录：/app（ruoyi-scheduler-pg 容器）；Compose 的独立 Worker 入口
ruoyi job worker --env=dockerpg
```

根 [docker-compose.pg.yml](../docker-compose.pg.yml) 提供 PostgreSQL、Redis、Web、Worker 和 Vue3 Web 前端；[docker.env](../docker.env) 仅保留旧调用的框架变量兼容，不是后端数据库配置入口。Compose 等待 PostgreSQL／Redis 健康，但 Worker 对 Web 仅要求 `service_started`，不证明任务表、HTTP 或调度已经就绪。Worker 不暴露 HTTP 端口，采用 `unless-stopped` 和 25 秒外部停止宽限；内部清理预算默认 15 秒，强制退出后仍须核对执行结果。

### Web、Worker 与协调机制

| 组件 | 职责与边界 | 来源 |
|---|---|---|
| Web | FastAPI 工厂、路由／权限、数据库与缓存初始化、插件 HTTP 生命周期，以及日志消费、OIDC 等应用后台资源；任务管理只校验／保存配置或提交执行请求，不在请求进程执行业务任务。 | [ruoyi-fastapi-backend/server.py](../ruoyi-fastapi-backend/server.py)、[ruoyi-fastapi-backend/module_admin/service/job_service.py](../ruoyi-fastapi-backend/module_admin/service/job_service.py) |
| Web application leader | ApplicationLeaderCoordinator 获取、续期、失锁后重新竞争 Web 应用租约；OIDC 密钥生命周期与退出通知重试等循环仅在当前应用 leader 执行业务。它不导入调度器，也不代持调度租约；不能把 Web 的所有初始化或日志消费都说成只由 leader 执行。 | [ruoyi-fastapi-backend/config/application_leader.py](../ruoyi-fastapi-backend/config/application_leader.py)、[ruoyi-fastapi-backend/module_identity/service/runtime_service.py](../ruoyi-fastapi-backend/module_identity/service/runtime_service.py)、[ruoyi-fastapi-backend/module_admin/service/log_service.py](../ruoyi-fastapi-backend/module_admin/service/log_service.py) |
| Worker | serve_worker() 只初始化任务需要的数据库／Redis／SchedulerManager；取得调度租约的候选进程才启动 APScheduler、同步配置、触发定时任务和派发手动请求。不会启动 FastAPI、执行 Web／插件 HTTP 生命周期或依赖 Web 进程内状态。 | [ruoyi-fastapi-backend/config/scheduler/worker.py](../ruoyi-fastapi-backend/config/scheduler/worker.py)、[ruoyi-fastapi-backend/config/scheduler/manager.py](../ruoyi-fastapi-backend/config/scheduler/manager.py) |
| Worker lease | 调度键为 `<SCHEDULER_KEY_PREFIX>:leader:lock`，默认 `scheduler:leader:lock`，与 Web 的 `app:startup:lock` 独立。SchedulerLeaseGuard 在独立守护线程续租并监测事件循环停滞；失锁／续期故障／停滞时 fail-closed 终止本 Worker，实际调用前再次核对调度代次及数据库执行占用。 | [ruoyi-fastapi-backend/config/env.py](../ruoyi-fastapi-backend/config/env.py#L198-L230)、[ruoyi-fastapi-backend/common/constant.py](../ruoyi-fastapi-backend/common/constant.py)、[ruoyi-fastapi-backend/config/scheduler/lease.py](../ruoyi-fastapi-backend/config/scheduler/lease.py)、[ruoyi-fastapi-backend/config/scheduler/executors.py](../ruoyi-fastapi-backend/config/scheduler/executors.py) |
| Command client | SchedulerCommandClient 只建立短生命周期 Redis 连接发送最佳努力 PubSub 唤醒，不创建调度运行时。通知失败不会回滚已提交的配置／执行请求；数据库才是事实来源。 | [ruoyi-fastapi-backend/config/scheduler/client.py](../ruoyi-fastapi-backend/config/scheduler/client.py)、[ruoyi-fastapi-backend/module_admin/service/job_service.py](../ruoyi-fastapi-backend/module_admin/service/job_service.py) |

协调链路如下：

1. **配置变更：** JobService 在同一事务保存 `sys_job` 和 `sys_job_sync` 的版本／摘要，提交后调用 `request_scheduler_sync()`；Worker 重新读库并注册、更新或移除本地计划，再保存已应用版本／错误。`saved=true` 不是调度已生效，要核对 `syncStatus=applied` 与版本。
2. **手动执行：** Web 先将已保存配置的快照作为 `pending` 请求写入 `sys_job_execution`，提交后唤醒派发；Worker 领取请求并执行，接口返回的 `executionId` 用于后续追踪。每次重复提交都是新的请求，不能因为通知超时就盲目再次提交。
3. **漏通知补偿：** PubSub 不是可靠队列，默认配置同步间隔 30 秒、执行请求扫描间隔 1 秒；通知丢失后仍由周期扫描观察持久化状态，不承诺固定时限内一定执行。来源：[ruoyi-fastapi-backend/config/scheduler/synchronization.py](../ruoyi-fastapi-backend/config/scheduler/synchronization.py)、[ruoyi-fastapi-backend/config/scheduler/dispatcher.py](../ruoyi-fastapi-backend/config/scheduler/dispatcher.py)、[ruoyi-fastapi-backend/docs/scheduler_worker.md](../ruoyi-fastapi-backend/docs/scheduler_worker.md)。

同一部署可以有多个候选 Worker，但只能有一个持租约的活跃调度者；仅限制容器数量不能替代租约。数据库执行占用与计划时刻去重也不等于业务副作用的“恰好一次”：过期的 `submitted` 请求可恢复为待派发，过期的 `running` 记录标为 `unknown`，不自动重放。业务任务必须具备幂等与结果核对能力；来源：[ruoyi-fastapi-backend/module_admin/dao/job_runtime_dao.py](../ruoyi-fastapi-backend/module_admin/dao/job_runtime_dao.py)、[ruoyi-fastapi-backend/docs/scheduler_worker.md](../ruoyi-fastapi-backend/docs/scheduler_worker.md)。

### 业务定时任务怎么写

#### 任务函数与允许调用范围

1. 在 module_task 包内编写可导入的模块级 `def` 或 `async def` 函数，参数须能由 JSON 数组／对象表达，调用目标使用完整 Python 函数路径，**不带括号或参数拼接**。异步函数使用默认异步执行器，同步函数可以使用默认线程池或 `processpool`；进程池和持久化存储还要求函数引用、参数与触发器可序列化。校验入口为 [ruoyi-fastapi-backend/config/scheduler/job_adapter.py](../ruoyi-fastapi-backend/config/scheduler/job_adapter.py)。
2. 任务入口只组织后台执行，业务规则仍在服务层；异步数据库访问复用 DataSourceRegistry.session() 及现有服务，不从 Web 全局变量借会话，不在异步函数里调用阻塞数据库／网络操作。[ruoyi-fastapi-backend/module_task/file_task.py](../ruoyi-fastapi-backend/module_task/file_task.py) 的 scan_retention_reminders()、purge_recycle_bin() 展示分批调用文件服务，最多循环 100 批；reconcile_file_storage() 调用 FileReconcileService 的既有定时核对入口。日志复用项目 logger。
3. [ruoyi-fastapi-backend/module_task/scheduler_test.py](../ruoyi-fastapi-backend/module_task/scheduler_test.py) 提供 `job(*args, **kwargs)` 与 `async_job(*args, **kwargs)` 两个真实同步／异步示例，当前通过标准输出演示参数和执行时间；生产业务日志参照文件任务，不把演示中的 print() 当作新的日志规范。
4. **新增包内业务任务不需要修改 JobConstant.JOB_WHITE_LIST。** [ruoyi-fastapi-backend/common/constant.py](../ruoyi-fastapi-backend/common/constant.py#L80-L132) 的实际值是 `['module_task']`，不是逐函数列表；validate_allowed_target() 按带点的完整包前缀 `module_task.` 匹配，import_function() 用 importlib.import_module() 导入目标所在模块。因此在该包内新增可导入文件／函数，再配置完整调用目标即可，无需扩展底座白名单、修改应用入口或手工注册 SchedulerManager。现有 [ruoyi-fastapi-backend/module_task/__init__.py](../ruoyi-fastapi-backend/module_task/__init__.py) 导入两个样例模块，但不是动态导入新子模块的必需注册表；证据见 [ruoyi-fastapi-backend/config/scheduler/job_adapter.py](../ruoyi-fastapi-backend/config/scheduler/job_adapter.py#L85-L128)。
5. 白名单前缀检查不替代函数存在／可调用、签名、参数及调度配置校验；管理新增／普通编辑还复用 JobService._validate_job()。直接把调用目标放到 module_task 包外会被现有管理白名单拒绝；可在任务包内写薄入口调用业务服务，不能为此绕过校验或擅自改底座。新增功能／业务规则仍先按 [AGENTS.md「何时走 OpenSpec」](../AGENTS.md#何时走-openspec) 确认方案。

#### 后台管理配置与真实示例

在后台“系统监控 → 定时任务”（路由 `/monitor/job`）新增／修改任务。页面、权限按钮和参数解析见 [ruoyi-fastapi-frontend/vue3/web/src/views/monitor/job/index.vue](../ruoyi-fastapi-frontend/vue3/web/src/views/monitor/job/index.vue)、[ruoyi-fastapi-frontend/vue3/web/src/utils/job.js](../ruoyi-fastapi-frontend/vue3/web/src/utils/job.js)，后端管理复用 [ruoyi-fastapi-backend/module_admin/controller/job_controller.py](../ruoyi-fastapi-backend/module_admin/controller/job_controller.py)、[ruoyi-fastapi-backend/module_admin/service/job_service.py](../ruoyi-fastapi-backend/module_admin/service/job_service.py)。

| 配置项 | 当前含义 |
|---|---|
| jobName／jobGroup | 同一业务分组内任务名称唯一；业务分组默认 default。 |
| invokeTarget | 完整可导入函数路径，例如 `module_task.file_task.scan_retention_reminders`。 |
| jobArgs／jobKwargs | JSON 数组／JSON 对象；数组作为位置参数，对象键须对应函数参数，不使用逗号拼接或 Python 表达式。 |
| cronExpression／timeZone | Quartz Cron 表达式与 IANA 时区，示例为 `0 0 1 * * ?`、`Asia/Shanghai`；理论预览不是实际已安排的下次执行。 |
| jobStore／jobExecutor | 存储为 default／sqlalchemy／redis，执行器为 default／processpool；异步函数强制使用 default。业务分组与存储是不同字段。 |
| misfireGraceTime／coalesce／maxInstances | 分别为允许延迟秒数（null 不限）、是否合并积压计划、任务最大并发数（至少 1，定时与手动共享约束）；超限可被拒绝，不承诺排队。旧 misfirePolicy／concurrent 字段已被模型拒绝。 |
| status | `0` 正常／启用，`1` 暂停；管理新增默认暂停。保存后先检查同步状态，再启用或提交“执行一次”。 |

字段与校验来源：[ruoyi-fastapi-backend/module_admin/entity/vo/job_vo.py](../ruoyi-fastapi-backend/module_admin/entity/vo/job_vo.py)、[ruoyi-fastapi-backend/config/scheduler/job_adapter.py](../ruoyi-fastapi-backend/config/scheduler/job_adapter.py)。以下配置值来自真实任务及 PostgreSQL 初始化种子，不是虚构的注册函数：

| 调用目标 | jobArgs | jobKwargs | 种子 Cron／状态 |
|---|---|---|---|
| `module_task.scheduler_test.job` | `["new"]` | `{"test": 111}` | `0/20 * * * * ?`；暂停。另有无参及 `["test"]` 两条种子。 |
| `module_task.scheduler_test.async_job` | 可按其 `*args` 配置数组 | 可按其 `**kwargs` 配置对象 | 函数存在，但当前初始化 SQL 没有该异步示例的种子计划。 |
| `module_task.file_task.scan_retention_reminders` | `[]` | `{"remind_days": 7, "batch_size": 500}` | `0 0 1 * * ?`；启用，每天 01:00。 |
| `module_task.file_task.purge_recycle_bin` | `[]` | `{"retention_days": 30, "batch_size": 100}` | `0 0 2 * * ?`；暂停。永久清理有真实删除副作用。 |
| `module_task.file_task.reconcile_file_storage` | `[]` | `{"check_hash": false}` | `0 0 3 * * ?`；暂停。 |

以上种子时区均为 `Asia/Shanghai`；来源：[ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql](../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql#L875-L880)、[ruoyi-fastapi-backend/module_task/file_task.py](../ruoyi-fastapi-backend/module_task/file_task.py)、[ruoyi-fastapi-backend/module_task/scheduler_test.py](../ruoyi-fastapi-backend/module_task/scheduler_test.py)。

#### 通过 PostgreSQL 配置调度

新库初始化 SQL 已直接将完整调用目标、JSON 参数、Cron、时区和执行策略写入 `sys_job`，Worker 从数据库同步并调用 SchedulerJobs.register_job()，业务函数不自行调用 add_job()。下面两条是 [ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql](../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql#L877-L878) 的**原始种子示例，仅用于说明字段与配置方式**；已有库已有这些 ID，不可作为可直接重跑的新增命令，更不能重跑整份初始化 SQL。

```sql
insert into sys_job values(3, '系统默认（多参）', 'default', 'default', 'default', 'module_task.scheduler_test.job', '["new"]',  '{"test": 111}', '0/20 * * * * ?', 'Asia/Shanghai', 1, false, 1, '1', 'admin', current_timestamp, '', null, '');
insert into sys_job values(4, '文件保留期限提醒', 'default', 'default', 'default', 'module_task.file_task.scan_retention_reminders', '[]', '{"remind_days": 7, "batch_size": 500}', '0 0 1 * * ?', 'Asia/Shanghai', 1, false, 1, '0', 'admin', current_timestamp, '', null, '每天扫描即将到期和已到期的受保护文件');
```

已有库优先通过管理界面配置，保留权限、提交前校验、同事务版本记录与提交后通知。经批准的 SQL 配置数据变更应按真实表字段提供完整合法配置；它不经过管理入口的提交前白名单／签名校验，不能借此配置未批准目标。Worker 的周期全量扫描会读取已提交的最新配置，lock_job() 核对摘要并维护版本；也可使用 CLI 文档已有的同步请求，**只请求重读，不等待生效**：

```powershell
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-backend；来源：CLI 文档的 job sync 示例
ruoyi job sync --env=dev --yes
```

来源：[ruoyi-fastapi-backend/docs/cli_usage.md](../ruoyi-fastapi-backend/docs/cli_usage.md)、[ruoyi-fastapi-backend/config/scheduler/synchronization.py](../ruoyi-fastapi-backend/config/scheduler/synchronization.py)、[ruoyi-fastapi-backend/config/scheduler/jobs.py](../ruoyi-fastapi-backend/config/scheduler/jobs.py)、[ruoyi-fastapi-backend/module_admin/dao/job_runtime_dao.py](../ruoyi-fastapi-backend/module_admin/dao/job_runtime_dao.py)。涉及已有库结构变更／新增迁移文件的交付方式仍为 R2，不在此自行决定。

#### 如何确认已经执行

| 核对入口／表 | 能确认什么 | 来源 |
|---|---|---|
| 同步状态／sys_job_sync | configVersion、appliedVersion、syncStatus、syncError、实际计划的观测时刻；pending／failed 不是已应用，Cron 理论预览也不是执行证明。 | [ruoyi-fastapi-backend/module_admin/entity/do/job_runtime_do.py](../ruoyi-fastapi-backend/module_admin/entity/do/job_runtime_do.py)、[ruoyi-fastapi-backend/module_admin/service/job_service.py](../ruoyi-fastapi-backend/module_admin/service/job_service.py) |
| 运行记录／sys_job_execution | 按 executionId 核对 source（manual／cron）、status、计划／开始／结束时刻、耗时和 message；任务删除后仍可按执行 ID 查询。pending、submitted、running 均非成功终态；success／failed、missed、rejected、cancelled、unknown 分别表达结果或未执行原因。 | [ruoyi-fastapi-backend/module_admin/entity/do/job_runtime_do.py](../ruoyi-fastapi-backend/module_admin/entity/do/job_runtime_do.py)、[ruoyi-fastapi-frontend/vue3/web/src/utils/job.js](../ruoyi-fastapi-frontend/vue3/web/src/utils/job.js) |
| 调度日志／sys_job_log | 任务与执行 ID、调用配置快照、计划／实际时刻、耗时、异常；此表 status 为 `0` 正常、`1` 失败，不是执行记录的英文状态。执行状态与日志分别落库，短时无日志不能反推未执行。 | [ruoyi-fastapi-backend/config/scheduler/listener.py](../ruoyi-fastapi-backend/config/scheduler/listener.py)、[ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql](../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql#L953-L1001)、[ruoyi-fastapi-test/monitor/test_job_management.py](../ruoyi-fastapi-test/monitor/test_job_management.py) |
| Worker 进程日志与业务结果 | 核对启动同步、失锁／停滞／异常，以及文件任务自身完成日志和实际业务状态。内部 `_scheduler_job_sync`／`_scheduler_execution_dispatch` 不进入普通业务调度日志，不能只因日志表没有它们就认为没有扫描。 | [ruoyi-fastapi-backend/config/scheduler/manager.py](../ruoyi-fastapi-backend/config/scheduler/manager.py)、[ruoyi-fastapi-backend/config/scheduler/listener.py](../ruoyi-fastapi-backend/config/scheduler/listener.py)、[ruoyi-fastapi-backend/module_task/file_task.py](../ruoyi-fastapi-backend/module_task/file_task.py) |

### 本节待确认事项

| 编号 | 两边说法与出处 | 待确认处理 |
|---|---|---|
| R1【待确认】启动自检口径 | [.github/instructions/backend.instructions.md](../.github/instructions/backend.instructions.md) 的 §8 仍用 `python app.py --env=dev` 自检，未列独立 Worker；[ruoyi-fastapi-backend/docs/cli_usage.md](../ruoyi-fastapi-backend/docs/cli_usage.md) 推荐 `ruoyi app run --env=dev`，并明确其与原入口等价；[ruoyi-fastapi-backend/docs/scheduler_worker.md](../ruoyi-fastapi-backend/docs/scheduler_worker.md) 要求另起 Worker，[ruoyi-fastapi-backend/app.py](../ruoyi-fastapi-backend/app.py) 也仍支持原入口。 | 统一推荐入口与 Web／Worker 分别自检的文档口径；不是宣称旧入口已经失效。后端指令文件只用于发现差异，不作为本节命令依据。 |
| R2【待确认】已有库初始化／迁移交付 | [ruoyi-fastapi-backend/docs/scheduler_worker.md](../ruoyi-fastapi-backend/docs/scheduler_worker.md) 要求启动前完成初始化／迁移，[ruoyi-fastapi-backend/docs/cli_usage.md](../ruoyi-fastapi-backend/docs/cli_usage.md) 的 §4.3 给出 revision／upgrade 示例；但 [AGENTS.md「编码规范」](../AGENTS.md#编码规范) 明确 PostgreSQL SQL 脚本或 Alembic 方式尚未定，决策前不得自行新增迁移文件。 | 确认已有库的迁移基线、方式与交付步骤；CLI 入口存在不等于项目已有可直接使用的迁移基线。不得用重跑含 drop table 的初始化 SQL 代替升级。 |
| R3【待确认】改动模块的精确 pytest 目标 | [AGENTS.md「命令」](../AGENTS.md#命令) 只规定日常跑改动模块；[ruoyi-fastapi-backend/docs/cli_usage.md](../ruoyi-fastapi-backend/docs/cli_usage.md#L538-L556) 唯一单文件原例为 `ruoyi dev test tests/test_log_sanitize_util.py`，而当前文件实际位于 [ruoyi-fastapi-backend/tests/utils/test_log_sanitize_util.py](../ruoyi-fastapi-backend/tests/utils/test_log_sanitize_util.py)。源码允许传多个测试路径，但 CI／上述文档没有通用的业务模块专用命令表。 | 修正 CLI 过期示例，并按实际改动确认目录／文件目标；下节保留有效的原文关键字筛选示例，不把自行替换路径后的组合冒充已有原命令。 |
| R4【待确认】岗位独立 E2E 命令 | [ruoyi-fastapi-test/system/test_post_management.py](../ruoyi-fastapi-test/system/test_post_management.py) 已确认函数 test_post_management_page() 且标记为 e2e；[ruoyi-fastapi-test/README.md](../ruoyi-fastapi-test/README.md) 和 [.github/workflows/ci-e2e.yml](../.github/workflows/ci-e2e.yml) 只给出包含岗位的完整 `-m e2e` 命令，没有岗位文件／节点专用原命令。 | 确认并纳入岗位专用执行入口；本节提供可原样引用的完整命令，不将推导出来的单文件／节点命令写成既有文档事实。 |
| R5【待确认】完整 E2E 的独立 Worker 就绪 | [ruoyi-fastapi-backend/docs/scheduler_worker.md](../ruoyi-fastapi-backend/docs/scheduler_worker.md) 明确 Web 不调度；根 [docker-compose.pg.yml](../docker-compose.pg.yml) 有独立 Worker，但 [ruoyi-fastapi-test/docker-compose.test.pg.yml](../ruoyi-fastapi-test/docker-compose.test.pg.yml) 只有前端、Web、PostgreSQL、Redis，[ruoyi-fastapi-test/prepare_e2e_compose.py](../ruoyi-fastapi-test/prepare_e2e_compose.py) 隔离这些已有服务而不新增 Worker。与此同时 [.github/workflows/ci-e2e.yml](../.github/workflows/ci-e2e.yml) 跑完整 e2e，[ruoyi-fastapi-test/monitor/test_job_management.py](../ruoyi-fastapi-test/monitor/test_job_management.py) 等待调度同步、执行 success 和日志落库。 | 确认测试环境的 Worker 启动、共享配置／存储与就绪验证如何补齐；仅静态发现缺口，未实际运行，不能据此报告某次 CI 已失败或已通过。岗位 CRUD 本身不依赖调度，但完整 E2E 不可只验证 Web 就绪。 |

### 检查与测试命令

下列命令保留文档／CI 的原始参数；代码块注释为每条命令标明工作目录，来源在对应块前列出。测试范围须区分“全部后端测试路径”“CI 常规单元／契约集合”和“完整浏览器 E2E”，不能互相代称。测试前在所用环境准备 PostgreSQL 运行依赖、[ruoyi-fastapi-backend/requirements-test.txt](../ruoyi-fastapi-backend/requirements-test.txt) 与被测插件依赖；CI 的 AI 插件依赖安装步骤见 [.github/workflows/ci-backend.yml](../.github/workflows/ci-backend.yml)，本文不实际安装。

#### 后端 Ruff 与 pytest

**日常后端 Ruff**，来源：[AGENTS.md「命令」](../AGENTS.md#命令)。

```powershell
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-backend
ruff check .
```

**CI lint 与只读格式检查**，来源：[.github/workflows/ci-quality.yml](../.github/workflows/ci-quality.yml)。这两条在仓库根目录同时检查后端、浏览器测试和 CI 脚本，不是后端目录的裸命令。

```powershell
# 工作目录：C:\Projects\MDM
ruff check ruoyi-fastapi-backend ruoyi-fastapi-test .github/scripts .github/tests
# 工作目录：C:\Projects\MDM
ruff format --check ruoyi-fastapi-backend ruoyi-fastapi-test .github/scripts .github/tests
```

**日常改动范围 pytest**，按 AGENTS 只跑相关模块。当前 CLI 文档可原样引用的有效缩范围示例如下，来源：[ruoyi-fastapi-backend/docs/cli_usage.md](../ruoyi-fastapi-backend/docs/cli_usage.md#L538-L556)。它按 `sanitize` 关键字筛选，不等于任意改动模块的固定命令；精确路径与过期单文件示例见 R3。`dev test` 的 `targets` 支持一个／多个测试路径，底层由当前 Python 执行 pytest，证据为 [ruoyi-fastapi-backend/cli/groups/dev/command.py](../ruoyi-fastapi-backend/cli/groups/dev/command.py)、[ruoyi-fastapi-backend/cli/runtime/dev/support.py](../ruoyi-fastapi-backend/cli/runtime/dev/support.py)。

```powershell
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-backend；CLI 文档的关键字筛选示例
ruoyi dev test tests --keyword sanitize --maxfail=1 -q
```

**合并前全部后端测试路径**，来源：[ruoyi-fastapi-backend/docs/cli_usage.md](../ruoyi-fastapi-backend/docs/cli_usage.md#L538-L556)。以下 CLI 原命令将整个 tests 目标交给 pytest，不添加关键字或资源 marker 排除；`--output=json` 是 CLI 输出选项，不是 pytest 的过滤选项。外部服务／浏览器／原生制品类用例仍须按各自前提准备，不能保证未满足前提的用例都会执行。

```powershell
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-backend
ruoyi dev test tests --output=json
```

**后端 CI 的完整常规单元／契约集合与报告门禁**，来源：[.github/workflows/ci-backend.yml](../.github/workflows/ci-backend.yml)。原命令明确排除 browser、native、integration 标记；不是无条件运行所有测试，也不替代 Windows、时区、真实服务和浏览器专项。后端 pytest 的路径与 marker 配置另见 [ruoyi-fastapi-backend/pyproject.toml](../ruoyi-fastapi-backend/pyproject.toml)。

```powershell
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-backend
python -m pytest tests -q -m 'not browser and not native and not integration' --strict-markers --durations=20 --junitxml=target/ci/backend.xml
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-backend
python ../.github/scripts/check_test_report.py target/ci/backend.xml --allow-skips
```

#### 岗位浏览器 E2E 与完整集合

岗位用例已位于 [ruoyi-fastapi-test/system/test_post_management.py](../ruoyi-fastapi-test/system/test_post_management.py)，覆盖新增、查询、编辑、后端保存值、重置、删除及 finally 清理；原文命令只提供包含它的完整集合，岗位独立命令仍见 R4，不能把前端单元测试冒充岗位浏览器覆盖。

先准备**专用 PostgreSQL 测试数据库和 Redis**、运行中的 Vue3 Web／后端及测试管理员账号，不连接开发或业务数据库。按 [ruoyi-fastapi-test/README.md](../ruoyi-fastapi-test/README.md) 准备测试配置、关闭测试验证码并刷新缓存；浏览器用例有真实写入／删除副作用，共用服务时串行运行。完整集合还需要独立 Worker，测试 Compose 的缺口见 R5。浏览器安装原命令来源同一说明文件：

```powershell
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-test；已激活测试用虚拟环境
pip install -r requirements.txt
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-test
python -m playwright install chromium
```

**本机完整 E2E（含岗位）**，下列环境变量与命令原样来自 [ruoyi-fastapi-test/README.md](../ruoyi-fastapi-test/README.md) 的 PowerShell 示例。URL 须与实际测试服务一致；`TEST_SWAGGER_DISABLED` 须与后端 `APP_DISABLE_SWAGGER` 一致，不能把本机示例的 false 直接套到关闭 Swagger 的部署。

```powershell
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-test；以下变量均作用于本终端
$env:TEST_FRONTEND_URL = 'http://127.0.0.1:8083'
$env:TEST_BACKEND_URL = 'http://127.0.0.1:9099'
$env:FRONTEND_FRAMEWORK = 'vue3'
$env:TEST_SWAGGER_DISABLED = 'false'
$env:E2E_OUTPUT_DIR = 'target/e2e/vue3/browser'
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-test
python -m pytest -m e2e -v --durations=20 --junitxml=target/e2e/vue3/junit.xml
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-test
python ../.github/scripts/check_test_report.py target/e2e/vue3/junit.xml
```

**CI 完整 E2E 原命令**，来源：[.github/workflows/ci-e2e.yml](../.github/workflows/ci-e2e.yml)。仅整理其 PostgreSQL 部署使用的执行入口；CI 的地址由隔离 Compose 端口注入，不能假定仍为上述本机端口。

```powershell
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-test
python -m pytest -m e2e -v --durations=20 --junitxml=target/e2e/junit.xml
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-test
python ../.github/scripts/check_test_report.py target/e2e/junit.xml
```

#### 前端 PC 与移动端

两端均声明 `pnpm@11.28.6`、Node `^22.22.2 || ^24.15.0`；CI 使用 Node 22／24。**PC lint 脚本：无；移动端 lint 脚本：无。** `format:check` 是 Prettier 格式检查，不是 lint，也不凭某个配置依赖推断存在 ESLint／Stylelint 命令。

**PC 的全部包脚本**：以下每行工作目录均为 `C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\web`，来源均为 [ruoyi-fastapi-frontend/vue3/web/package.json](../ruoyi-fastapi-frontend/vue3/web/package.json) 的 scripts；命令列为包内原样定义，调用脚本使用 `pnpm run` 加对应脚本名，聚合定义中的 `&&` 由包脚本执行器处理，不作为 PowerShell 连写命令。

| 脚本 | 包内原样命令 |
|---|---|
| dev | `vite` |
| build:prod | `vite build` |
| build:docker | `vite build --mode docker` |
| build:stage | `vite build --mode staging` |
| format | `prettier --write .` |
| format:check | `prettier --check .` |
| test | `pnpm run test:unit && pnpm run test:contract` |
| test:unit | `pnpm run test:auth-center && pnpm run test:plugin && pnpm run test:job && pnpm run test:session` |
| test:contract | `pnpm run test:time` |
| test:job | `node tests/run-tests.js job` |
| test:plugin | `node tests/run-tests.js plugins` |
| test:auth-center | `node tests/run-tests.js auth-center` |
| test:time | `node --test tests/time/time.test.js` |
| preview | `vite preview` |
| test:session | `node --experimental-vm-modules --test tests/security/logout.test.mjs` |

**移动端的全部包脚本**：以下每行工作目录均为 `C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\mobile`，来源均为 [ruoyi-fastapi-frontend/vue3/mobile/package.json](../ruoyi-fastapi-frontend/vue3/mobile/package.json) 的 scripts；同样列出原样包内定义，不宣称所有平台脚本均被 CI 验收。

| 脚本 | 包内原样命令 |
|---|---|
| format | `prettier --write .` |
| format:check | `prettier --check .` |
| test:time | `pnpm run test:contract` |
| test:unit | `node --experimental-vm-modules --test tests/behavior.test.mjs` |
| test:contract | `node --test tests/time*.test.js` |
| test | `pnpm run test:unit && pnpm run test:contract` |
| dev | `uni -p mp-weixin` |
| build | `pnpm run build:mp-weixin` |
| dev:app | `uni -p app` |
| dev:custom | `uni -p` |
| dev:h5 | `uni --host` |
| dev:h5:ssr | `uni --ssr` |
| dev:mp-alipay | `uni -p mp-alipay` |
| dev:mp-baidu | `uni -p mp-baidu` |
| dev:mp-kuaishou | `uni -p mp-kuaishou` |
| dev:mp-lark | `uni -p mp-lark` |
| dev:mp-qq | `uni -p mp-qq` |
| dev:mp-toutiao | `uni -p mp-toutiao` |
| dev:mp-weixin | `uni -p mp-weixin` |
| dev:quickapp-webview | `uni -p quickapp-webview` |
| dev:quickapp-webview-huawei | `uni -p quickapp-webview-huawei` |
| dev:quickapp-webview-union | `uni -p quickapp-webview-union` |
| build:app | `uni build -p app` |
| build:custom | `uni build -p` |
| build:h5 | `uni build` |
| build:h5:ssr | `uni build --ssr` |
| build:mp-alipay | `uni build -p mp-alipay` |
| build:mp-baidu | `uni build -p mp-baidu` |
| build:mp-kuaishou | `uni build -p mp-kuaishou` |
| build:mp-lark | `uni build -p mp-lark` |
| build:mp-qq | `uni build -p mp-qq` |
| build:mp-toutiao | `uni build -p mp-toutiao` |
| build:mp-weixin | `uni build -p mp-weixin` |
| build:quickapp-webview | `uni build -p quickapp-webview` |
| build:quickapp-webview-huawei | `uni build -p quickapp-webview-huawei` |
| build:quickapp-webview-union | `uni build -p quickapp-webview-union` |
| open:dev | `weapp open -p dist/dev/mp-weixin` |
| open:build | `weapp open -p dist/build/mp-weixin` |
| weapp:login | `weapp login` |
| upload:dev | `weapp upload -p dist/dev/mp-weixin -v 1.0.0 -d "dev version"` |
| upload:build | `weapp upload -p dist/build/mp-weixin -v 1.0.0 -d "release version"` |
| up:pkg | `pnpm up -rLi "!@dcloudio/*"` |
| up:uniapp | `pnpm dlx @dcloudio/uvm@latest` |

**两端格式检查调用**，脚本依据为上述两个包；Quality 的实际单端命令为 `pnpm dlx prettier@3.9.10 --check .`，来源：[.github/workflows/ci-quality.yml](../.github/workflows/ci-quality.yml)。这里仅原样提取 Bash 循环里的单端子命令，以 PowerShell 工作目录注释展示，不复制 Bash 的目录切换／连写语法。

```powershell
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\web；包脚本格式检查
pnpm run format:check
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\mobile；包脚本格式检查
pnpm run format:check
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\web；Quality 单端原命令
pnpm dlx prettier@3.9.10 --check .
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\mobile；Quality 单端原命令
pnpm dlx prettier@3.9.10 --check .
```

**PC 的 CI 安装、测试与构建调用**，来源：[.github/workflows/ci-frontend.yml](../.github/workflows/ci-frontend.yml)、[ruoyi-fastapi-test/README.md](../ruoyi-fastapi-test/README.md)。聚合 test 脚本存在，但 CI 分别调用 test:unit 与 test:contract；契约测试在 UTC、Asia/Shanghai、America/New_York 三个宿主时区各跑一次，下方保留其测试子命令，不将一次本机调用冒充三时区验证。

```powershell
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\web
pnpm install --frozen-lockfile
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\web
pnpm run test:unit
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\web
pnpm run test:contract
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\web
pnpm run build:prod
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\web
pnpm run build:docker
```

**移动端的 CI 安装、测试与构建调用**，来源同为 [.github/workflows/ci-frontend.yml](../.github/workflows/ci-frontend.yml)、[ruoyi-fastapi-test/README.md](../ruoyi-fastapi-test/README.md)；test:contract 也在上述三种宿主时区重复运行。

```powershell
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\mobile
pnpm install --frozen-lockfile
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\mobile
pnpm run test:unit
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\mobile
pnpm run test:contract
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\mobile
pnpm run build:h5
# 工作目录：C:\Projects\MDM\ruoyi-fastapi-frontend\vue3\mobile
pnpm run build:mp-weixin
```

Mobile H5 真实登录／资料 smoke 另有 CI 步骤：先已有 H5 构建与 Chromium，工作目录回仓库根目录；原命令来源同一工作流与测试说明，不是移动端 lint。

```powershell
# 工作目录：C:\Projects\MDM
python .github/scripts/mobile_smoke.py --framework vue3
```

**命令来自文档与 CI 配置，未实际运行**。
