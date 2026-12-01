# RuoYi-FastAPI 项目测试套件

这里集中维护 RuoYi-FastAPI 的浏览器 E2E、跨工程时间契约和移动端行为测试。后端单元与契约测试位于 `ruoyi-fastapi-backend/tests`，前端各工程的测试位于自身 `tests` 目录。前端仅使用 Vue3，Web 和 Mobile 两个工程共用后端。

## CI 分类与触发

统一入口 [ci.yml](../.github/workflows/ci.yml) 始终生成执行计划，再调用六个分类工作流：

| 分类 | 工作流 | 主要检查 |
| --- | --- | --- |
| Quality | [ci-quality.yml](../.github/workflows/ci-quality.yml) | Python/Vue3 两个前端工程格式、actionlint、选路与失败门禁测试、Vue3 四份 Compose 配置 |
| Backend | [ci-backend.yml](../.github/workflows/ci-backend.yml) | Python 3.10–3.14 单元与契约、Windows CLI/路径、三种宿主时区 |
| Frontend | [ci-frontend.yml](../.github/workflows/ci-frontend.yml) | Node 22/24 × Vue3 Web/Mobile 共 4 组合：单元测试、三时区契约、Web prod/docker、移动端 H5/微信及 H5 登录 |
| Integration | [ci-integration.yml](../.github/workflows/ci-integration.yml) | 双数据库时间持久化、插件发布、Vue3 HTTPS 代理与 SSE/WebSocket |
| E2E | [ci-e2e.yml](../.github/workflows/ci-e2e.yml) | Vue3 Web 的独立数据库和应用容器、Chromium 登录/权限/29 个菜单页面/时区，以及全部业务操作用例 |
| Native | [ci-native.yml](../.github/workflows/ci-native.yml) | Rust fmt/clippy、Windows/Linux × Python 3.10–3.14 的真实原生制品 |

PR 按 `.github/scripts/ci_plan.py` 的变更影响规则选择分类与 Vue3 Web/Mobile 工程，框架标识仅为 `vue3`。单个移动端的改动只运行对应前端工程，不触发 Web E2E 或 Rust Native。共享依赖和 CI 变更触发全部分类；仅文档变更运行 Quality。PR E2E 使用 Python 3.12，Vue3 Web 分别测试 MySQL 和 PostgreSQL，共 2 个组合。`master` 推送、每天 UTC 18:21（北京时间次日 02:21）及手动 `full=true` 扩展为五个 Python 版本（3.10–3.14）× 两种数据库，共 10 个 E2E 组合；插件发布集成测试也覆盖这五个版本。手动 `full=false` 运行所有分类的 PR 规模矩阵。

Vue3 Web 执行全部 `e2e` 用例，当前收集 109 项。覆盖账号资料与锁屏、系统管理 CRUD 与授权、文件上传下载、插件和 OAuth 管理、缓存与服务监控、强退、任务执行及日志、代码生成和表单构建。选择器按实际 Element Plus 组件适配，保留真实 API 响应、保存值与清理断言；表单导出用例校验 Vue 组件内容。完整模式与 PR 模式使用同一套业务用例。

统一入口的 `Result` 是最终必需检查：被计划选中的分类必须成功，未选中分类才允许跳过。仓库管理员需要将分支保护的旧必需检查改为该检查。专用浏览器、原生和时区任务还检查 JUnit，防止零用例或缺依赖导致的跳过被当作通过。常规后端任务允许预期的平台跳过，但必须实际执行用例。

Python 测试保留 JUnit，后端任务记录慢项耗时；失败浏览器用例附带截图、trace、控制台与服务日志。下载对应 Actions artifact 即可定位问题，前端单元和构建输出可在 job 日志中查看。本地产物统一写入各工程 `target/ci`、`target/e2e` 或 `target/plugin-network-smoke/vue3`。后端 `--durations` 用于持续观察慢项，不对执行时间设未经测量的目标。

## 按分类本地验证

以下命令在仓库根目录执行。后端按资源需求标记 `browser`、`native`、`integration`，不按目录名称排除测试；例如 `tests/plugins/integration` 中不需要真实服务的安全测试仍由 Backend 执行。

```bash
python -m pip install -r .github/requirements.txt
python -m pytest .github/tests -q
python .github/scripts/check_compose.py

cd ruoyi-fastapi-backend
python -m pip install -r requirements.txt -r requirements-test.txt
python ../.github/scripts/install_ai_test_dependencies.py
python -m pytest tests -m 'not browser and not native and not integration' --strict-markers --durations=20
```

```bash
# 在对应前端工程执行
pnpm run test:unit
pnpm run test:contract
# Mobile 工程额外执行
pnpm run build:h5
pnpm run build:mp-weixin

# 返回仓库根目录，安装 Chromium 后验证实际 H5 构建
python -m pip install playwright==1.64.0
python -m playwright install chromium
python .github/scripts/mobile_smoke.py --framework vue3
```

`mobile_smoke.py` 的 `--framework` 仅接受 `vue3`，验证实际 H5 构建的登录、会话持久化和个人资料。移动端 CI 在 PR 与完整模式中均构建 H5 和微信小程序，日志上传至 Frontend artifact；Native 分类用于 Rust 插件。

Vue3 Web/Mobile 两个前端工程统一使用 Prettier 3.9.10、相同的格式规则和 `format` / `format:check` 命令：`format` 格式化整个工程，`format:check` 只检查。Web 使用 `pnpm run format`，Mobile 使用 `pnpm format`。Quality 遍历 Vue3 的 Web/Mobile 两端执行同版本检查，各工程的 `.prettierignore` 排除构建产物、锁文件、第三方兼容代码、历史夹具及生成文件。

## 功能特性

- 使用默认方式手动启动前后端服务或`Docker Compose`自动启动项目前后端服务
- 测试环境已禁用验证码功能
- 验证登录流程和认证机制
- 测试所有受保护的页面功能
- 验证未登录用户访问受保护页面时的重定向行为

## 依赖安装

```bash
pip install -r requirements.txt
python -m playwright install chromium
```

## 使用方法

### Windows 原生 E2E（无需 Docker）

#### 准备隔离环境

- 使用独立 Git worktree，固定到待测提交并核对两边的 `git rev-parse HEAD`，不要复制开发环境的本地覆盖文件。Web 和 Worker 均从隔离检出的后端目录启动，让相对 `vf_admin`、日志与开发文件分开。Vite 代理固定指向 `127.0.0.1:9099`，启动前确认 `9099` 和 `8083` 无冲突；如需停开发服务，先确认并安排分时运行。
- 准备专用 PostgreSQL 测试库和非特权账号。可以使用同一个 PostgreSQL 服务，但要核实测试账号对实际开发库没有 `CONNECT` 权限，包括经 `PUBLIC` 获得的权限；隔离不成立时改用独立 PostgreSQL 实例。只在已确认的**空测试库**运行含 `DROP TABLE` 的[基线](../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql)，再按[增量迁移约定](../ruoyi-fastapi-backend/sql/migrations/README.md)执行并核对台账；已有库不得重跑基线。仅在测试库用 [disable_captcha.sql](disable_captcha.sql) 将验证码设为 `false`；Web 启动后验证从测试缓存读到的实际状态。
- 使用独立 Redis／Memurai **实例与端口**、独立数据文件和日志，不以开发实例的另一个逻辑库代替。Memurai 多实例须符合本机许可。不要对开发缓存执行清理；测试也只用自己的实例。
- 在隔离后端目录准备 Git 忽略的 `.env.e2e`／`.env.e2e.local`。`--env=e2e` 负责选文件，应用仍使用 `APP_ENV=dev`；优先级为**外部环境变量 > `.env.e2e.local` > `.env.e2e`**。启动前核对实际加载值，避免继承开发覆盖。Web 和 Worker 使用相同的 E2E `DB_SOURCES`、`REDIS_*`、独立 `SCHEDULER_KEY_PREFIX` 和专用 `JWT_SECRET_KEY`。
- Web 配置为 `APP_HOST=127.0.0.1`、`APP_PORT=9099`、`APP_ROOT_PATH=/dev-api`、`APP_RELOAD=false`、`APP_WORKERS=1`、`APP_DISABLE_SWAGGER=false`、`RUOYI_PLUGIN_FRONTEND_FRAMEWORK=vue3`。本次岗位验收沿用 [E2E Compose 的传输设置](docker-compose.test.pg.yml)：**`TRANSPORT_CRYPTO_ENABLED=false`、`TRANSPORT_CRYPTO_MODE=off`，仅限隔离 E2E**。页面对象直接断言浏览器收到的明文业务码，启用传输加密不属于本次岗位验收的配置。
- 凭据只在本机受保护的配置中设置，不放进仓库或报告。若用本机密码文件，Windows 上 `pgpass.conf` 保存为无 BOM 的 UTF-8，只配置 E2E 目标；本次使用 `db_ssl_mode=require`，已实测两个 PostgreSQL 驱动在 `db_password` 为空时均可使用该密码文件登录。没有专用凭据时不要改用开发账号。

#### 安装依赖、验证收集与 harness

在**隔离 worktree 根目录**执行。岗位和 harness 不需要额外安装 AI 插件依赖；岗位验收使用 `APP_DEFAULT_ENABLED_PLUGINS=''`，不自动启用 AI 插件。

```powershell
Set-Location .\ruoyi-fastapi-backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-pg.txt -r ..\ruoyi-fastapi-test\requirements.txt
python -m pip check
Set-Location ..\ruoyi-fastapi-test
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path (Get-Location).Path 'target\e2e\playwright-browsers'
python -m playwright install chromium
$postNode = 'system\test_post_management.py::test_post_management_page'
python -m pytest --collect-only -q -m e2e $postNode
if ($LASTEXITCODE -ne 0) { throw '岗位 E2E 收集失败' }
python -m pytest -m harness -q --junitxml=target\e2e\harness.xml
if ($LASTEXITCODE -ne 0) { throw '浏览器 harness 失败' }
python ..\.github\scripts\check_test_report.py target\e2e\harness.xml
if ($LASTEXITCODE -ne 0) { throw 'harness JUnit 门禁失败' }
```

岗位收集应恰好为 1 项。`harness` 不需要应用服务，但会启动 Chromium；收集成功和 harness 通过都不等于真实岗位测试通过。任一步返回非零时，先诊断再继续。

#### 启动并核对测试服务

在隔离检出的后端目录，分别在两个已激活该虚拟环境的终端执行：

```powershell
# 终端一：Web
ruoyi app run --env=e2e
# 终端二：独立 Worker；完整集合必需
ruoyi job worker --env=e2e
```

在隔离检出的 PC 前端目录启动 Vite：

```powershell
pnpm install --frozen-lockfile
$env:BROWSER = 'none'
pnpm run dev --host 127.0.0.1 --port 8083 --strictPort
```

核对 `9099` 与 `8083` 的监听进程确实属于本轮测试，Web OpenAPI、Vite 页面及代理均可用。经 `http://127.0.0.1:8083/dev-api/captchaImage` 应收到 `captchaEnabled=false`；代理下的 `/dev-api/transport/crypto/frontend-config` 应返回 `data.transportCryptoEnabled=false`。Worker 就绪以专用 Redis 中调度命名空间的 `health` 为 `leader`、PID 与 `leader:lock` 的所有者匹配本轮 Worker，以及日志确认初次数据库同步成功为准。Web 可访问或 Worker 进程存在都不能代替就绪。

#### 运行岗位真实 E2E

在隔离检出的 `ruoyi-fastapi-test` 目录，用同一虚拟环境运行：

```powershell
$env:TEST_FRONTEND_URL = 'http://127.0.0.1:8083'
$env:TEST_BACKEND_URL = 'http://127.0.0.1:9099'
$env:FRONTEND_FRAMEWORK = 'vue3'
$env:TEST_SWAGGER_DISABLED = 'false'
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path (Get-Location).Path 'target\e2e\playwright-browsers'
$run = Join-Path 'target\e2e' ('post-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
$env:E2E_OUTPUT_DIR = Join-Path $run 'browser'
$report = Join-Path $run 'junit.xml'
python -m pytest -m e2e -v 'system\test_post_management.py::test_post_management_page' "--junitxml=$report"
$pytestExit = $LASTEXITCODE
if (-not (Test-Path -LiteralPath $report)) { throw "pytest 退出码 $pytestExit，未生成 JUnit" }
python ..\.github\scripts\check_test_report.py $report
if ($pytestExit -ne 0 -or $LASTEXITCODE -ne 0) { throw '岗位 E2E 或 JUnit 门禁失败' }
```

`TEST_SWAGGER_DISABLED` 必须与后端 `APP_DISABLE_SWAGGER` 一致；`FRONTEND_FRAMEWORK` 及可选的 `TEST_FRONTEND_FRAMEWORK` 只接受 `vue3`。报告门禁不允许失败、跳过或零执行。岗位闭环应为 1 通过、0 失败、0 跳过；失败保留 JUnit、截图、trace 和控制台诊断（如已创建浏览器上下文），均留在被 Git 忽略的 `target` 目录。结束后只停止本轮新启动的测试进程，保留诊断。

#### 完整集合（Windows 本机尚未验收）

岗位通过后，另行确认完整范围、独立 Worker 就绪及资源充足，再在同样的隔离环境**串行**运行；沿用上述测试终端配置，改用独立报告目录：

```powershell
$run = Join-Path 'target\e2e' ('full-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
$env:E2E_OUTPUT_DIR = Join-Path $run 'browser'
$report = Join-Path $run 'junit.xml'
python -m pytest -m e2e -v --durations=20 "--junitxml=$report"
$pytestExit = $LASTEXITCODE
if (-not (Test-Path -LiteralPath $report)) { throw "pytest 退出码 $pytestExit，未生成 JUnit" }
python ..\.github\scripts\check_test_report.py $report
if ($pytestExit -ne 0 -or $LASTEXITCODE -ne 0) { throw '完整 E2E 或 JUnit 门禁失败' }
```

完整集合含缓存、强退、文件和任务等真实副作用，还要用任务用例验证配置 `applied`、执行 `success` 与日志落库。`-m 'e2e and smoke'` 仅用于快速定位，不代替完整验收。

**本机验证记录（2026-12-01，源码 `2e232dc`）：** Windows 原生岗位收集 1 项；harness 58 通过、0 失败、0 跳过，JUnit 为 `target/e2e/harness.xml`。首次岗位运行收到加密响应、未通过明文业务码断言，诊断位于 `target/e2e/post`。按上述测试专用传输设置复跑后，岗位真实 E2E 1 通过、0 失败、0 跳过，报告门禁通过，数据库无残留岗位测试记录，复跑报告为 `target/e2e/post-ci-profile/junit.xml`。这些路径相对于隔离检出的测试目录。完整集合、Worker 任务执行和日志落库、Compose／CI 均未在本次验收中运行。

### 方式二：使用Docker

#### 进入测试目录

```bash
cd ruoyi-fastapi-test
```

#### 启动 Docker 服务

测试目录的 `ruoyi-fastapi-test/docker.env` 默认设置 `FRONTEND_FRAMEWORK=vue3`，且仅支持该值；Compose 使用 Vue3 Web 工程和 nginx 配置，并将 `RUOYI_PLUGIN_FRONTEND_FRAMEWORK=vue3` 传入后端，使插件依赖检查和安装使用相同框架分类。进入测试目录后，执行下方命令，通过 `--env-file docker.env` 显式加载配置。

```bash
# MySQL版本
docker compose --env-file docker.env -f docker-compose.test.my.yml up -d --build
# PostgreSQL版本
docker compose --env-file docker.env -f docker-compose.test.pg.yml up -d --build
```

#### 运行测试

```bash
pip install -r requirements.txt
python -m pytest -m e2e -v --durations=20
```

### 方式三：复现 CI 独立容器环境

在测试目录执行下方命令生成专用项目。生成配置保留真实应用配置，移除固定容器名，使用随机 loopback 端口和专属网络/数据卷，避免与开发环境冲突。`--database` 可选 `mysql`、`postgresql`，`prepare_e2e_compose.py` 的 `--framework` 仅接受 `vue3`。

```bash
python prepare_e2e_compose.py --database mysql --framework vue3 --python-version 3.12 --project ruoyi-ci-local --output target/e2e/compose.json
docker compose -f target/e2e/compose.json up -d --build --wait --wait-timeout 240
docker compose -f target/e2e/compose.json port ruoyi-frontend 80
docker compose -f target/e2e/compose.json port ruoyi-backend-my 9099
```

将上述两个地址加上 `http://`，分别写入终端环境变量 `TEST_FRONTEND_URL`、`TEST_BACKEND_URL`，并将 `FRONTEND_FRAMEWORK` 设置为 `vue3`；PostgreSQL 后端服务名为 `ruoyi-backend-pg`。Bash 使用 `export NAME=value`，PowerShell 使用 `$env:NAME = 'value'`。

```bash
python -m pytest -m e2e -v --durations=20 --junitxml=target/e2e/junit.xml
python ../.github/scripts/check_test_report.py target/e2e/junit.xml
docker compose -f target/e2e/compose.json down --volumes --remove-orphans
```

浏览器基础设施自身的测试通过 `python -m pytest -m harness -q` 执行，无需应用服务。所有用例复用会话级 Chromium，每个用例使用独立 context 和 API 客户端；断言失败后由 fixture 收集诊断并回收资源。可以通过 `TEST_BROWSER_CHANNEL=msedge` 或 `TEST_BROWSER_EXECUTABLE` 指定本机浏览器，默认使用 Playwright Chromium。

登录夹具和实际 UI 登录遇到 HTTP 429 时，按服务端 `Retry-After` 有界等待后重试，不修改后端限流配置。共用后端与 Redis 的完整用例应串行执行，避免争用同一限流桶；CI 使用独立资源的矩阵任务可以并行。

## 测试内容

### 登录测试

- 验证登录页面正常加载
- 验证登录流程（测试环境已禁用验证码）
- 测试认证后的页面访问

### 页面访问和功能测试

页面清单以两份初始化 SQL 的 `sys_menu` 中 29 个页面菜单及 Vue3 Web 的实际 `router/views` 为依据。测试连接 Vue3 Web 的真实构建或开发服务，执行完整业务契约。

| 页面范围（Vue3 Web） | 实际路由 | 功能验收 |
| --- | --- | --- |
| 用户、角色、菜单、部门、岗位（5 页） | `/system/user`、`role`、`menu`、`dept`、`post` | 新增、查询、编辑、删除及相关授权功能 |
| 字典、参数、通知公告（3 页） | `/system/dict`、`config`、`notice` | 字典数据及业务记录增删改查 |
| 操作日志、登录日志（2 页） | `/system/log/operlog`、`/system/log/logininfor` | 查询、操作详情、单条删除和清空 |
| 文件（1 页） | `/system/file` | 公开/私有文件上传、查询、详情及哈希核对、下载字节核对、删除、恢复并再次下载、永久清理 |
| 插件（1 页） | `/system/plugin` | 搜索/空态/重置、清单详情各标签、运行指标刷新、依赖报告与安装计划、拓扑安装计划、审计查询与重置 |
| OAuth 应用、资源、范围（3 页） | `/system/oauth/client`、`resource`、`scope` | UI 新增、筛选、编辑、停用、启用；应用密钥一次性展示；API 核对持久化状态 |
| OAuth 会话、授权、签名密钥（3 页） | `/system/oauth/session`、`grant`、`key` | 会话筛选/重置/空态，访问禁止策略创建与解除，签名服务真实状态和轮换表单校验 |
| 在线用户、定时任务（2 页） | `/monitor/online`、`/monitor/job` | 登录后强退，任务配置与调度日志 |
| 数据、服务、缓存监控及缓存列表（4 页） | `/monitor/druid`、`server`、`cache`、`cacheList` | 真实服务/缓存数据、缓存操作；数据监控当前是应用自身的占位页面，只验证实际页面内容 |
| 传输加密、OAuth 审计（2 页） | `/monitor/transportCrypto`、`/monitor/oauthAudit` | 真实监控状态、刷新、审计查询与导出 |
| 表单构建、代码生成、系统接口（3 页） | `/tool/build`、`gen`、`swagger` | 表单组件及导出、生成配置与预览/下载、Swagger 配置对应的可用/关闭状态 |

此外覆盖首页、个人中心、字典数据、用户分配角色、角色分配用户、调度日志、代码生成配置等非菜单入口，以及登录守卫与三种浏览器时区。每个页面至少核对主体或特定业务组件；仅出现侧边栏标题不能证明目标页面加载成功。

账户与错误页另有独立交互用例：个人中心修改昵称、电话和邮箱后核对 API 持久化及刷新回显，再恢复原资料；锁屏验证空密码/错误密码拒绝、锁定期间的路由守卫以及正确密码返回锁前页面；401/404 返回首页后继续打开个人中心。认证中心登录、同意授权和改密入口使用真实功能状态接口，验证未启用或缺少交互上下文时进入错误说明页，并通过返回按钮回到原登录页，不依赖外部身份提供方或模拟响应。

OAuth 管理测试可以在默认 `OIDC_ENABLED=false` 配置下执行。签名密钥页核对真实服务状态与表单校验；会话页核对真实查询和空态，不声称已验收 OIDC 协议登录、会话撤销或签名密钥激活/退役。应用、资源、范围的删除接口按产品契约执行软停用，测试用唯一标识创建记录，并在结束时停用自己的记录、解除自己的访问禁止策略。

插件用例按真实运行能力核对开发预演或生产阻断：开发模式下验证依赖预演请求为 `dryRun=true`、策略为 `plan_only`、实际依赖安装按钮不可用；生产 `built/service` 模式下验证业务码 `601`、依赖异常或能力阻断的具体原因、警告提示及不可执行的操作。所有分支都验证没有实际安装请求，操作前后的安装版本、状态、启用设置不变；不会安装或卸载插件、执行依赖安装或清理插件审计日志。操作审计允许真实空数据，并验证筛选请求参数、返回列表与界面行数及重置行为。

### 认证测试

- 验证未登录用户访问受保护页面时被重定向到登录页
- 验证登录后可以访问受保护页面

## 通用时间契约

`time-contract` 维护 Vue3 的时间工具回归测试，覆盖 Web、移动端和缺少原生 Intl 的移动端实现，验证 RFC 3339、日期合法性、epoch 单位、DST 缺失/重复时间和表单往返。固定时间样例用于验证边界行为，不依赖真实业务数据、数据库、浏览器、构建产物或 `.cache` 中预先生成的文件。

前端目录为 `ruoyi-fastapi-frontend/vue3/{web,mobile}`，框架标识仅为 `vue3`。先在各工程中按依赖清单安装依赖，再从仓库根目录运行：

```bash
node ruoyi-fastapi-test/time-contract/run-host-timezones.mjs
# 也可显式指定 Vue3
node ruoyi-fastapi-test/time-contract/run-host-timezones.mjs vue3
```

脚本默认验证 Vue3，通过自身位置定位仓库，在 UTC、Asia/Shanghai 和 America/New_York 三个独立进程中执行；更换检出目录或从其他目录调用不影响路径解析。各工程中的测试入口负责导入自身时间工具，共享契约不写死本机绝对路径。

## 配置说明

使用 `docker-compose.test.my.yml`或`docker-compose.test.pg.yml`启动服务，默认前端端口为 `80`，后端端口为 `9099`。测试环境已禁用验证码功能。

## 注意事项

1. 本机直接运行只需要数据库、Redis、Python、Node 和浏览器；只有容器方式需要 Docker 和 Docker Compose
2. 确保选用的前端端口与后端 `9099` 未被占用，测试 URL 与实际监听地址一致
3. 仅使用专用测试数据库和 Redis；共用这些资源的测试顺序运行，每轮保留独立 JUnit 和浏览器诊断目录
4. 测试使用默认管理员账户：用户名 `admin`，密码 `admin123`
