---
description: "新增或修改后端 pytest、前端 Node 测试、浏览器 Playwright E2E 与测试环境时使用。"
applyTo: "ruoyi-fastapi-backend/tests/**,ruoyi-fastapi-test/**,ruoyi-fastapi-frontend/vue3/web/tests/**,ruoyi-fastapi-frontend/vue3/mobile/tests/**"
---

# 测试编码规范

测试验证业务与契约，不为检查变绿修改预期、跳过或删除失败用例。命令和权限见 [AGENTS.md](../../AGENTS.md)，环境风险见 [架构地图第三部分](../../docs/architecture-map.md#启动命令与定时任务)。

## 1. 覆盖与组织

- 新功能或修 bug 要配测试；修 bug 先证明失败场景再证明修复。
- 名称描述行为，按 Arrange / Act / Assert 组织，一个用例聚焦一种规则。
- 后端放 `ruoyi-fastapi-backend/tests/` 对应模块／层；前端放各包 `tests/`；真实浏览器闭环放 `ruoyi-fastapi-test/`，不混成同一测试层。
- 按风险覆盖：正常、非法／边界参数、未登录／无权限、不存在、业务冲突和回滚；涉及分页、时间、缓存、幂等、并发时配对应测试。
- mock 外部边界，不 mock 掉被测的业务本身；数据库约束、真实事务、跨进程行为需要集成证据，不能只靠 mock 断言。
- fixtures 最小化，数据相互独立；时间固定或注入；不依赖执行顺序、开发库、外网或真实密钥；文件用临时目录，资源和测试记录最终清理。
- 新接口的最小测试集（建议）：①每个业务校验的失败分支（重复、不存在、越权）；②写操作失败会回滚；③列表的分页与筛选至少一条正常路径；④涉及数据权限的接口，覆盖越权分支。

## 2. 后端 pytest

目录镜像源码：`tests/module_admin/service/test_<名>_service.py`、`tests/module_admin/controller/test_<名>_controller.py`；新业务模块用 `tests/module_<业务名>/service/`、`tests/module_<业务名>/controller/`。命名 `test_<行为>_<条件或结果>`，异步测试加 `@pytest.mark.asyncio`，多组输入用 `@pytest.mark.parametrize`；测试函数同样写 `-> None`（ruff 的类型注解规则适用测试）。

三种写法，照抄现有文件：

1. **service + 真实数据**（[部门服务测试](../../ruoyi-fastapi-backend/tests/module_admin/service/test_dept_service.py)）：`sqlite+aiosqlite:///:memory:` 内存库，`Base.metadata.create_all(tables=[X.__table__])` 只建被测表，`finally` 里 `await engine.dispose()`。用来验证数据结果与事务。
2. **service + 假会话**（同上）：`SimpleNamespace(commit=AsyncMock(), rollback=AsyncMock())` 加 `patch.object(XxxDao, '方法', AsyncMock(side_effect=…))`，断言 rollback 被调用、commit 未被调用。用来验证回滚与异常包装。
3. **controller**（[部门控制器测试](../../ruoyi-fastapi-backend/tests/module_admin/controller/test_dept_controller.py)、[任务控制器测试](../../ruoyi-fastapi-backend/tests/module_admin/controller/test_job_controller.py)）：`inspect.unwrap(controller 函数)` 去掉装饰器后直接调用，`patch.object` 替换 Service，验证数据范围、参数传递等分支；路由、方法、真实权限或认证依赖和响应契约要另有用例覆盖，不能只靠去掉装饰器的调用。

要点：

- 项目数据库是 PostgreSQL，SQLite 内存库验证不了 PG 专有行为（唯一约束报错、类型、排序规则、时区列等）。依赖这些行为的用例标 `@pytest.mark.integration`，在专用 PostgreSQL 上跑；不能因为 SQLite 通过就声称约束已验证。
- 异步依赖用 `AsyncMock` 或 monkeypatch，区分同步与异步调用；验证关键参数和结果，不只断言"被调用"。
- service 测试验证规则与 commit／rollback；VO 测试验证实际校验链。
- 其他参考：[用户服务测试](../../ruoyi-fastapi-backend/tests/module_admin/service/test_user_service.py)。新业务模块不要照抄岗位模块的缺口：它没有专用后端测试（backlog T-30）。
- 沿用已注册的 pytest markers（`browser`、`native`、`integration`、`contract`），不新增未注册的 marker。隔离集合不静默混入日常检查。
- 测试代码同样受 ruff 与 pre-commit 约束，提交前用 `python -m pre_commit run --all-files`。
- 日常只跑改动相关的路径；合并前按 AGENTS.md 的 `not browser and not native and not integration` 集合加 `--strict-markers` 检查。分别报告各集合，不把日常测试当全量验收。

## 3. 前端 Node 测试

- 沿用包内的 Node 工具与脚本，不自行换 Vitest／Jest 或加依赖（两端 devDependencies 里都没有）。
- 行为测试验证状态、操作、失败收尾和 API 契约，不只做源码字符串匹配；源码契约检查不冒充页面交互或真机覆盖。
- 新用例要确认被 `test:unit`／`test:contract`／运行器收集：只放文件不代表 `pnpm run test` 会执行它；必要的入口修改限定在本次范围。
- mock 请求、时钟与浏览器／uni 边界，结束后恢复。
- 只给纯逻辑（utils、权限、时间、会话）写单测；页面交互靠手工冒烟与 E2E。

## 4. 浏览器与环境

- 复用 [BrowserHarness](../../ruoyi-fastapi-test/common/browser_harness.py) 与页面对象；用稳定的语义定位和可观察状态等待，不靠固定 sleep。
- CRUD 验证保存、持久化、查询、删除，不只看标题或提示；新增普通管理菜单要同步 [页面目录](../../ruoyi-fastapi-test/common/page_catalog.py)。
- 只在专用测试库、Redis、隔离存储和独立 Worker 上运行，启动前核对隔离，不在开发库或生产库跑破坏性 E2E。
- 定时任务验证配置 applied、执行记录／结果及日志，不用 HTTP 就绪代替 Worker。E2E Compose 缺 Worker 的影响仍是 T-34【待确认】，不声称环境验收通过。
- 精确的 E2E 命令见 [AGENTS.md「命令」](../../AGENTS.md#命令) 和 [测试 README 的 Windows 原生流程](../../ruoyi-fastapi-test/README.md#windows-原生-e2e无需-docker)（T-29，岗位用例已在 Windows 隔离环境验证）；未列出的命令不编造。岗位通过不等于完整集合通过，完整集合与 Worker 闭环仍属 T-34。
- 失败先报告原因和证据，区分断言失败、环境缺失、未收集、未运行；截图、报告不提交，记录实际命令、范围和结果。
