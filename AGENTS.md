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
- Web 启动：【待补】  Worker 启动：【待补】
- 后端检查（在 ruoyi-fastapi-backend 下）：ruff check .
- 后端测试：日常只跑改动模块的 pytest，合并前跑全量
- 前端检查（在 ruoyi-fastapi-frontend/vue3/web 或 vue3/mobile 下）：【待补，以各自 package.json scripts 为准】
- 不确定命令时先查 docs/ 或 package.json，不要凭记忆编造。

### 目录与权限

| 区域 | 目录 | 规则 |
|---|---|---|
| 业务区 | ruoyi-fastapi-backend/module_<业务名>/，分层 controller / service / dao / entity(do, vo)；现有的 plugins/ai/ 也按业务区处理 | 主要工作区 |
| 业务定时任务 | ruoyi-fastapi-backend/module_task/ | 由 worker 执行；不自行另起调度 |
| 前端业务 | PC 端 ruoyi-fastapi-frontend/vue3/web/src；移动端 ruoyi-fastapi-frontend/vue3/mobile/src | 主要工作区 |
| 系统管理 | ruoyi-fastapi-backend/module_admin/、module_generator/、module_plugin/ | 小改可以；大改先走 OpenSpec |
| 底座 | ruoyi-fastapi-backend/ 下的 app.py server.py common/ config/ middlewares/ utils/ exceptions/ sub_applications/ module_identity/ plugins/core/ cli/ | 只调用，不修改；必须改时先走 OpenSpec 并说明理由 |
| 冻结区 | 【待定】 | 不改、不扩展 |
| 测试 | 单元/服务 ruoyi-fastapi-backend/tests；浏览器 E2E ruoyi-fastapi-test | 业务功能必须配测试 |

底座不得反向依赖业务模块。

### 何时走 OpenSpec
- 【OpenSpec 尚未启用】仓库里还没有 OpenSpec 目录。启用前，下面"必须走 OpenSpec"的情形，改为先给出书面方案，用户确认后再动手；不要自行执行 /opsx 命令。
- 必须走 /opsx:propose：新增功能或业务模块、改业务规则、改表结构、改底座。
- 直接做：改字段文案、调样式、修小 bug、补测试、改文档。
- 拿不准时，先问用户走不走，不要自行决定跳过。
- 走 OpenSpec 时，设计未经用户确认前不开始写代码。

### 编码规范
- 业务规则写在 service 层；controller 只管入参出参与权限；dao 只管数据访问。
- 新增接口必须有权限标识和测试。
- 只写 PostgreSQL 语法。表结构变更方式：【待定：alembic 或 SQL 脚本；倾向 SQL 脚本，尚未评估 alembic】，定下之前不得自行新增迁移文件。
- 命名、函数长度、注释等细则见 .github/instructions/（目前有 backend.instructions.md、frontend.instructions.md）。
- 保持与相邻代码一致的风格，不顺手重构无关代码。
- 不写无意义注释；复杂业务规则需用中文注释写明"为什么"。

### 禁止
- 不恢复 MySQL、Vue2、React 相关内容。仓库里的 MySQL 残留（如 *.my 文件、.env.dockermy、sql/ruoyi-fastapi.sql）暂不处理，留待首次使用 OpenSpec 时统一清理；不要顺手清理，也不要新增 MySQL 相关内容。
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
- 运行了哪些检查（ruff、pytest、前端 lint），各自结果；未运行的说明原因。
- 改动文件清单。
- 复用了哪些现有能力（给出路径）。
- 未解决事项、【待确认】项、对规范或文档的更新建议。
- diff 范围与任务（或 tasks.md）一致，无无关改动。

检查未通过时，如实汇报失败，不得声称完成。
