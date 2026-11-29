---
description: "新增或修改后端 pytest、前端 Node 测试、浏览器 Playwright E2E 与测试环境时使用。"
applyTo: "ruoyi-fastapi-backend/tests/**,ruoyi-fastapi-test/**,ruoyi-fastapi-frontend/vue3/web/tests/**,ruoyi-fastapi-frontend/vue3/mobile/tests/**"
---

# 测试编码规范

测试验证业务与契约，不为检查变绿修改预期、跳过或删除失败用例。命令和权限见 [AGENTS.md](../../AGENTS.md)，环境风险见 [架构地图第三部分](../../docs/architecture-map.md#启动命令与定时任务)。

## 1. 覆盖与组织

- 新功能／修 bug 配测试；修 bug 先证明失败场景再证明修复，名称描述行为，按 Arrange / Act / Assert 组织，用例聚焦一种规则。
- 后端放 `ruoyi-fastapi-backend/tests/` 对应模块／层；前端放各包 tests；真实浏览器闭环放 `ruoyi-fastapi-test/`，不混成同一测试层。
- 按风险覆盖正常、非法／边界参数、未登录／无权限、不存在、业务冲突和回滚；涉及分页／时间／缓存／幂等／并发时配对应测试。
- mock 外部边界，不 mock 掉被测业务；数据库约束、真实事务、跨进程行为需集成证据，不能只靠 mock 断言。
- fixtures 最小化，数据独立；时间固定／注入，不依赖顺序、开发库、外网或真实密钥；文件用临时目录，资源和测试记录最终清理。

## 2. 后端 pytest

- 异步依赖用 AsyncMock／monkeypatch，区分同步与异步调用；验证关键参数和结果，不只断言“被调用”。
- service 验证规则及 commit／rollback；controller 验证路由、方法、真实权限／认证依赖和响应契约；VO 验证实际校验链。
- 参考 [用户服务测试](../../ruoyi-fastapi-backend/tests/module_admin/service/test_user_service.py)、[任务控制器测试](../../ruoyi-fastapi-backend/tests/module_admin/controller/test_job_controller.py)。
- 沿用已注册 pytest markers，browser／native／integration 等隔离集合不静默混入日常检查，不新增未注册 marker。
- 日常跑改动相关路径；合并前按 AGENTS 的 `not browser and not native and not integration` 集合与 strict-markers 检查，分别报告各集合，不把日常测试当全量验收。

## 3. 前端 Node 测试

- 沿用包内 Node 工具与脚本，不自行换 Vitest／Jest 或加依赖；行为测试验证状态、操作、失败收尾和 API 契约，不只做源码字符串匹配。
- 新用例须确认被 test:unit／test:contract／运行器收集；仅放文件不代表 `pnpm run test` 会执行它，必要的入口修改限定本次范围。
- mock 请求、时钟与浏览器／uni 边界，结束恢复；源码契约检查不冒充页面交互或真机覆盖。

## 4. 浏览器与环境

- 复用 [BrowserHarness](../../ruoyi-fastapi-test/common/browser_harness.py) 与页面对象，用稳定语义定位和可观察状态等待，不靠固定 sleep 猜完成。
- CRUD 验证保存／持久化／查询／删除，不只看标题或提示；新增普通管理菜单同步 [页面目录](../../ruoyi-fastapi-test/common/page_catalog.py)。
- 只在专用测试库、Redis、隔离存储和独立 Worker 上运行，启动前核对隔离，不在开发库／生产库跑破坏性 E2E。
- 定时任务验证配置 applied、执行记录／结果及日志，不用 HTTP 就绪代替 Worker；E2E Compose 缺 Worker 的影响仍为 T-34【待确认】，不声称环境验收通过。
- 精确 E2E 命令先查 README／CI／地图；T-29 专用命令及本机验收未完成前不编造已验证入口。
- 失败先报告原因及证据，区分断言失败、环境缺失、未收集、未运行；截图／报告不提交，记录实际命令、范围和结果。