## AGENTS.md

本文件是 AI 的唯一常驻指令。细节在 docs/，按需读取，不要一次读入全部。

### 项目概述

基于 RuoYi-FastAPI 二次开发的 Web 项目。
- 后端：ruoyi-fastapi-backend，FastAPI + SQLAlchemy（异步）
- 前端：ruoyi-fastapi-frontend/vue3/web（PC 端）与 ruoyi-fastapi-frontend/vue3/mobile（移动端，uni-app），仅 Vue3
- 数据库：仅 PostgreSQL；缓存：Redis
- Web 服务与 Job Worker 独立部署（见 ruoyi-fastapi-backend/docs/scheduler_worker.md）
- 开发环境：Windows + PowerShell，命令一律给 PowerShell 写法

### 开始任何任务前
- 先读 docs/architecture-map.md：目录职责、可复用能力、新增模块清单。
- 需要模块依赖或类关系时，读 ruoyi-fastapi-backend/docs/codemap/dot/<模块>/：先 packages_*.dot，再相关 classes_*.dot。
- 再读要修改的相关源码。以源码为准；与文档冲突时，指出冲突，不要自行选边。
- 已有能力（鉴权、权限装饰器、分页、统一响应、日志、字典、工具函数）不得重复实现。

### 命令

工作目录均相对仓库根目录。浏览器测试的本机验证范围见下方。
- 后端 Python 命令需先激活虚拟环境（在 ruoyi-fastapi-backend 下）。
- 本机 pnpm / node 不在系统 PATH 时，每个新打开的 PowerShell 先设置一次 PATH，具体命令见 docs/playbook.md §5.1；找不到 pnpm 命令时先检查这一步。
- Web 启动（在 ruoyi-fastapi-backend 下）：`ruoyi app run --env=dev`
- Worker 启动（在 ruoyi-fastapi-backend 下，另开终端）：`ruoyi job worker --env=dev`
  - Web 不执行定时任务；涉及定时任务的改动，必须同时启动 Worker 才能验证。
- 后端检查（在 ruoyi-fastapi-backend 下）：`ruff check .`
- 提交门禁（在仓库根目录，先激活后端环境并设置 Node PATH）：`python -m pre_commit run --all-files`；安装与日常用法见 docs/playbook.md §5.2。仅检查 Ruff／Prettier，不替代测试或前端语义 lint。
- 后端测试（在 ruoyi-fastapi-backend 下）：
  - 日常只跑改动相关的文件或目录：`python -m pytest <测试路径> -q`，或 `ruoyi dev test <测试路径> -q`
  - 合并前跑 CI 常规集合：`python -m pytest tests -q -m 'not browser and not native and not integration' --strict-markers`
- PC 端前端检查（在 ruoyi-fastapi-frontend/vue3/web 下）：`pnpm run format:check`、`pnpm run test`、`pnpm run build:prod`。没有 lint 脚本。
- 移动端前端检查（在 ruoyi-fastapi-frontend/vue3/mobile 下）：`pnpm run format:check`、`pnpm run test`。没有 lint 脚本。
- Windows 原生岗位 E2E（在 `ruoyi-fastapi-test` 下，使用隔离检出的虚拟环境）：
  - 只收集：`python -m pytest --collect-only -q -m e2e system\test_post_management.py::test_post_management_page`，已确认收集 1 项。
  - 真实运行：`python -m pytest -m e2e -v system\test_post_management.py::test_post_management_page`，已在 Windows 隔离环境通过 1 项。先按 [测试 README 的 Windows 原生流程](ruoyi-fastapi-test/README.md#windows-原生-e2e无需-docker) 核对专用 PostgreSQL、独立 Redis、文件存储和启动配置，并保存 JUnit、执行报告门禁。
  - 岗位通过不等于完整 E2E 通过。完整集合还须验证独立 Worker 的调度和执行结果，见 [架构地图 R5](docs/architecture-map.md#本节待确认事项)（backlog T-34，尚未验收）。
- 不确定命令时先查 docs/ 或 package.json，不要凭记忆编造。

### 目录与权限

| 区域 | 目录 | 规则 |
|---|---|---|
| 业务区 | ruoyi-fastapi-backend/module_<业务名>/，分层 controller / service / dao / entity(do, vo)；现有的 plugins/ai/ 也按业务区处理 | 主要工作区 |
| 业务定时任务 | ruoyi-fastapi-backend/module_task/ | 由 worker 执行；不自行另起调度。新增任务写在该目录下即可，无需改 JOB_WHITE_LIST（白名单为 module_task 包前缀） |
| 前端业务 | PC 端 ruoyi-fastapi-frontend/vue3/web/src；移动端 ruoyi-fastapi-frontend/vue3/mobile/src | 主要工作区 |
| 系统管理 | ruoyi-fastapi-backend/module_admin/、module_generator/、module_plugin/ | 小改可以；大改先走 OpenSpec |
| 底座 | ruoyi-fastapi-backend/ 下的 app.py server.py common/ config/ middlewares/ utils/ exceptions/ sub_applications/ module_identity/ plugins/core/ cli/ | 只调用，不修改；必须改时先走 OpenSpec 并说明理由 |
| 冻结区 | 【待定】 | 不改、不扩展 |
| 测试 | 单元/服务 ruoyi-fastapi-backend/tests；浏览器 E2E ruoyi-fastapi-test | 业务功能必须配测试 |

二次开发优先实现新的业务功能；现有系统管理能力按可复用的平台底座看待，不因 module_ 目录名归为新增业务，也不为追求历史代码的纯单向依赖而重构。上表的修改权限保持不变。

**新增代码**不得新增底座反向依赖业务模块的关系（含修改已有文件时新增的依赖）。既有 6 类依赖登记为[已知宿主/装配依赖例外](docs/architecture-map.md#已知宿主装配依赖例外d-01)，允许保留，不授权复制或扩大例外；确需新增例外时先给书面方案并获确认。

### 何时走 OpenSpec
- 【OpenSpec 尚未启用】仓库里还没有 OpenSpec 目录。启用前，下面"必须走 OpenSpec"的情形，改为先给出书面方案，用户确认后再动手；不要自行执行 /opsx 命令。
- 必须走 /opsx:propose：新增功能或业务模块、改业务规则、改表结构、改底座。
- 直接做：改字段文案、调样式、修小 bug、补测试、改文档。
- 拿不准时，先问用户走不走，不要自行决定跳过。
- 走 OpenSpec 时，设计未经用户确认前不开始写代码。

### 编码规范
- 业务规则写在 service 层；controller 只管入参出参与权限；dao 只管数据访问。
- 新增接口必须有权限标识和测试。
- 只写 PostgreSQL 语法。表结构变更方式：手写 PostgreSQL 增量脚本，放 ruoyi-fastapi-backend/sql/migrations/，命名与登记规则见该目录 README；每个结构改动必须同时提交脚本并在 sys_schema_migration 登记。不新增 alembic 迁移、不补 alembic/versions/。已有库升级只跑增量脚本，不依赖启动时的 create_all 补列。
- 编码细则按任务读取 [.github/instructions/](.github/instructions/)：后端 [backend](.github/instructions/backend.instructions.md)、PC [frontend](.github/instructions/frontend.instructions.md)、移动端 [mobile](.github/instructions/mobile.instructions.md)、测试 [testing](.github/instructions/testing.instructions.md)、PostgreSQL [sql](.github/instructions/sql.instructions.md)、脚本 [scripts](.github/instructions/scripts.instructions.md)；不要一次读入全部。规范不代表所有检查都已接入自动门禁：目前只有 Ruff／Prettier 的提交门禁（见 docs/playbook.md §5.2）。
- 保持与相邻代码一致的风格，不顺手重构无关代码。
- 不写无意义注释；复杂业务规则需用中文注释写明"为什么"。

### 禁止
- ruoyi db 系列命令与 alembic 一并冻结，保留在底座中，不再使用；不得运行该命令组的任何命令（包括 check、current、heads、history 等诊断命令），不得新增 SQL 迁移子命令或改造该命令组。不新增 alembic 迁移文件，不补 alembic/versions/，不删除现有 CLI／alembic 文件或依赖；表结构变更仅使用 SQL 增量脚本 + sys_schema_migration 台账。
- 不修改 sql/migrations/ 下已发布的脚本，只能追加新脚本。
- 不恢复 MySQL、Vue2、React 相关内容。仓库里的 MySQL 残留暂不处理，留待首次使用 OpenSpec 时统一清理（范围盘点见 docs/vibe-coding-backlog.md 的 D-02）：包括 Compose／Dockerfile 中的 *.my 文件、.env.dockermy.example、sql/ruoyi-fastapi.sql、requirements.txt 中的 asyncmy／PyMySQL、测试目录的 MySQL 编排，以及 CI 里的 MySQL 作业。不要顺手清理，也不要新增 MySQL 相关内容；CI 里仍有 MySQL 作业，不代表新代码需要兼容 MySQL。
- 不引入未讨论的新依赖；确需新增时先说明理由并等待确认。
- 不为通过测试而修改、跳过或删除测试；测试失败时先说明原因。
- 不提交 .env、密钥、运行时数据、.venv*、缓存、测试输出。
- 不手工编辑 ruoyi-fastapi-backend/docs/codemap/dot/ 下的生成产物，改用 ruoyi-fastapi-backend/docs/codemap/generate.ps1 重新生成；codemap/README.md 中的生成信息需人工更新。
- 不在没有被要求时执行 git push、git reset --hard、删除分支等破坏性操作。
- 不修改冻结区和底座，除非任务明确要求。

### 工作方式
- 先说计划再动手：列出将改的文件和范围；超出任务范围的改动先问。
- 小步提交：一个 task 一个 commit，提交信息用 类型: 简述（如 feat:、fix:、docs:、test:、chore:）。
- 需求不清楚、有多种合理做法、或发现文档与代码矛盾时，列出选项并询问，不要猜。
- 不确定的事实标【待确认】，不要写成确定结论。

### 保持文档同步
- 新增、删除、移动模块或包，或改变分层和依赖：同步更新 docs/architecture-map.md，并按 ruoyi-fastapi-backend/docs/codemap/README.md 的更新规则决定是否重新生成 Pyreverse 产物。
- 仅改函数内部实现、文案、注释、测试：无需更新。
- AI 犯了值得记录的错误：提示用户追加到 docs/playbook.md 第 10 节踩坑记录，对策要落到具体位置（改本文件、加 lint 规则或补测试）。

### 完成标准

任务结束前必须完成并汇报：
- 运行了哪些检查（后端 ruff 与 pytest；前端 format:check、test，PC 端另有 build:prod），各自结果；未运行的说明原因。
- 改动文件清单。
- 复用了哪些现有能力（给出路径）。
- 未解决事项、【待确认】项、对规范或文档的更新建议。
- diff 范围与任务（或 tasks.md）一致，无无关改动。

检查未通过时，如实汇报失败，不得声称完成。
