# Vibe Coding 方法论（mdm_practice 项目）

> 整理日期：2026-11-18（2026-11-19 修订：代码地图改名为 `docs/architecture-map.md`，并纳入 Pyreverse 结构图；2026-12-23 复核修订：更正提示词位置、待决事项状态、分区表与启动清单）
> 适用项目：基于 RuoYi-FastAPI 二次开发的 Web 项目（仓库 `mdm_practice`）
> 文档性质：方法论初稿，随实践迭代，状态标记见第 7 节"待决事项"

---

## 1. 背景与目标

**项目现状**

- 代码来源：RuoYi-FastAPI，整理后作为二次开发的基础。
- 已完成的整理：删除 Vue2 和 React 前端（只保留 Vue3）；Job Worker 与 Web 服务拆分。
- 技术栈：FastAPI + SQLAlchemy（后端）、Vue3（前端）、PostgreSQL（数据库）、Redis。
- 开发环境：VS Code + GitHub Copilot（Windows）。
- 项目复杂度不高，方法论要轻量，**必须可执行**。

**方法论目标**

1. Vibe Coding 的成果更可靠。
2. 代码人类可读、可维护。
3. 方法论可复用，并能不断打磨完善。

**初始想法（已采纳并细化）**

| # | 想法 | 落地方式 |
|---|---|---|
| 1 | 先分析代码，让 AI 不必每次重读、在框架内开发 | `docs/architecture-map.md`（Copilot 生成、人审阅的代码地图）+ `ruoyi-fastapi-backend/docs/codemap/`（Pyreverse 生成的结构图），均随仓库维护 |
| 2 | 用 OpenSpec 规范化流程 | 新功能/改表/改规则走 OpenSpec 变更流程 |
| 3 | 制定编码规范 | `AGENTS.md`（硬规则）+ `.github/instructions/`（细则）+ 轻量工具门禁 |
| 4 | 需求→设计→编码→测试用成熟工具约束 AI | OpenSpec + ruff / prettier（pre-commit）/ pytest + CI，不为每个环节单独配工具；前端语义 lint 暂缓（backlog T-20） |
| 5 | 形成可复用、可迭代的方法论 | `docs/playbook.md` 含流程、模板、踩坑记录；待办统一记在 `docs/vibe-coding-backlog.md` |

---

## 2. 方法论骨架：三层

### 第 1 层：项目记忆（让 AI 懂代码）

- **`AGENTS.md`**（仓库根目录，保持精简，目前约 100 行）：技术栈与启动命令、目录职责、必须遵守与禁止清单、完成标准；细则放 `docs/` 和 `.github/instructions/`。
- **`docs/architecture-map.md`**：代码地图，由 Copilot 生成、人工审阅，是 AI 的日常入口。分区说明目录职责、可复用能力（鉴权、权限装饰器、分页、统一响应、日志、字典、代码生成器等）所在位置、"新增一个业务模块要改哪些文件"的检查清单、启动命令与定时任务。记录的是**约定和判断**。
- **`ruoyi-fastapi-backend/docs/codemap/`**：Pyreverse 生成的结构图（仅 `dot/`，按模块分目录），入库共享。记录的是**机械提取的结构事实**，用来核对 architecture-map 并作为补充查询。生成方法和更新规则见该目录下的 `README.md`。
- 规则：**改了结构就更新 architecture-map**，并按 `codemap/README.md` 的更新规则重新生成结构图，否则会过期。
- 先让 AI 生成初稿，人来审，审的是"这是不是我真正想要的约定"。

### 第 2 层：变更规范（让 AI 按流程做）

采用 OpenSpec，适合已有代码库（brownfield），轻量、流程灵活。

- 安装要求：Node.js 20.19.0 及以上；`npm install -g @fission-ai/openspec@latest`。
- 初始化：`openspec init`（用 Copilot 时可 `openspec init --tools github-copilot`，会生成 `.github/skills/` 和 `.github/prompts/` 下的文件）。本仓库的 `.github/skills/` 下已有三个地图提示词目录（`architecture-map-1-structure`、`architecture-map-2-new-module`、`architecture-map-3-runtime`），init 后先看 `git diff`，确认它们和 `AGENTS.md` 没被覆盖或改动。
- 1.0 之后命令已改为 `/opsx:*` 系列，旧的 `/openspec:proposal` 等已移除。核心流程：
  - `/opsx:explore`：需求不清楚时先探索
  - `/opsx:propose <名称>`：生成变更目录（`proposal.md`、`specs/`、`design.md`、`tasks.md`）
  - `/opsx:apply`：按 `tasks.md` 实现
  - `/opsx:verify`（扩展配置）：对照 spec 检查
  - `/opsx:archive`：归档并把 spec 增量合并进主 spec
- **注意**：具体命令以安装版本和官方文档为准（用 `openspec --version` 确认）。
- **使用边界**：
  - 小改动（改字段、调样式）直接做，不走 OpenSpec。
  - 新增功能、改业务规则、改表结构才走 propose。

### 第 3 层：质量门禁（让结果可靠、可读）

规范文字 AI 会忘，工具检查不会。上游已提供大部分基础设施，复用并精简即可：

- 后端：`ruff`（`.github/ruff.toml`、`backend/ruff.toml`）、`pytest`。
- 前端：`prettier`（`format:check`）与单元测试，PC 端另有 `build:prod`；两端都没有 lint 脚本（backlog T-20 暂缓，不新增 ESLint）。
- 提交门禁：`pre-commit` 只检查 Ruff 与 Prettier（见 [playbook §5.2](playbook.md#52-轻量提交门禁t-20)），不替代测试。
- CI：`.github/workflows/` 下已有 backend / frontend / e2e / integration / native / quality 等（继承自上游，仍包含 MySQL 作业，见 backlog D-02）。
- 在 `AGENTS.md` 规定：**每次任务结束前必须运行检查并汇报结果**。
- 测试分层运行：日常只跑改动模块的测试加 `ruff`，合并前跑 CI 常规集合（底座测试很多，全量较慢）。

---

## 3. 从需求到上线的流程

| 阶段 | 人做什么 | AI 做什么 | 产出 |
|---|---|---|---|
| 需求 | 一两句话说清目标和边界 | explore 提问澄清、指出遗漏 | proposal.md |
| 设计 | **审 spec 和 design（最重要的人工关口）** | 给出表结构、接口、权限点，说明复用了哪些现有能力 | specs/、design.md |
| 编码 | 看 diff，不必盯每一行 | 按 tasks.md 逐项实现，每项一个小提交 | 代码 + git 提交 |
| 测试 | 确认验收场景 | 先为核心逻辑和接口写测试，再跑通 | 测试 + 检查结果 |
| 收尾 | 人工走一遍主流程 | verify 对照 spec，archive 合并规范 | spec 与代码一致 |

**核心原则**

1. **人只守两个关口**：设计审批、最终验收，其余交给 AI 加自动检查。
2. **小步提交**：一个 task 一个 commit，便于回滚和阅读。
3. **"可读"具体化**：把函数长度、命名风格、注释要求、业务规则集中在 service 层等写进规范，否则无法检查。

---

## 4. 仓库现状分析（基于更正后的目录树）

### 4.1 整体形态

这是一套"大底座"，远超标准 RuoYi-FastAPI：

- **身份中心**：`module_identity`（OAuth/OIDC：授权、令牌、会话、密钥、审计）。
- **插件系统**：`plugins/`、`module_plugin`，含 Rust 原生插件示例和 `ai` 插件。
- **命令行工具**：`cli/`（命令组、TUI、向导）。
- **基础设施**：传输加密、文件管理、调度器（`config/scheduler`，含 `worker.py`、`client.py`、`lease.py`）、`config/application_leader.py`。
- **测试**：`backend/tests`（单元/服务）、`ruoyi-fastapi-test`（浏览器 E2E）、`.github/tests`（CI 契约）。

因此二次开发的核心问题是：**哪些是底座（只调用，不修改），业务代码写在哪里。**

### 4.2 已确认解决

- 前端只剩 `vue3`（`web` 与 `mobile`），生成器模板只剩 `js / python / sql / vue`。
- Web 与 Worker 拆分已有实现与文档（`ruoyi-fastapi-backend/docs/scheduler_worker.md`）。
- `.local/redis`、`build/`、`egg-info`、`vf_admin/` 等运行时/构建产物已不在树中。
- 有本地 PG 开发说明 `local_postgresql.md`（位于后端 `docs/` 下，路径未逐个核对）。

### 4.3 代码分区

以仓库根 `AGENTS.md`「目录与权限」为准，下表与其保持一致：

| 区域 | 内容 | AI 权限 |
|---|---|---|
| 底座 | 后端 `app.py`、`server.py`、`common/`、`config/`、`middlewares/`、`utils/`、`exceptions/`、`sub_applications/`、`module_identity/`、`plugins/core/`、`cli/` | 只调用；改动必须走 OpenSpec 并说明理由 |
| 系统管理 | `module_admin`（用户、角色、菜单、字典、文件、任务等）、`module_generator`、`module_plugin` | 小改可以，大改走 OpenSpec |
| 业务区 | 新建 `module_<业务名>/`，沿用 `controller / service / dao / entity(do, vo)` 分层；现有 `plugins/ai/` 也按业务区处理 | 主要工作区 |
| 业务定时任务 | `module_task/`（现有 `file_task.py`、`scheduler_test.py`），由 worker 执行 | 业务后台任务写在这里，不自行另起调度 |
| 前端业务 | PC 端 `ruoyi-fastapi-frontend/vue3/web/src`、移动端 `ruoyi-fastapi-frontend/vue3/mobile/src`（`src/` 内部结构待确认） | 主要工作区 |
| 测试 | 单元/服务测试放 `ruoyi-fastapi-backend/tests`；浏览器 E2E 放 `ruoyi-fastapi-test` | 业务功能必须配测试 |
| 冻结区 | 待定（见第 7 节 #3） | 不改、不扩展 |

---

## 5. 针对 GitHub Copilot + VS Code 的落地配置

| 文件 | 位置 | 用途 |
|---|---|---|
| `AGENTS.md` | 仓库根目录 | 常驻指令，**唯一事实源**。VS Code 支持，且可在子目录放嵌套 `AGENTS.md` 只对该目录生效。不建 `copilot-instructions.md`，避免与 `AGENTS.md` 形成两份常驻规则；编码规范细则放 `.github/instructions/` |
| `*.instructions.md` | `.github/instructions/` | 按路径自动附加：当 AI 创建或修改的文件匹配 `applyTo` 规则时自动带上 |
| `SKILL.md` | `.github/skills/<名称>/` | 本仓库用来存放三个地图提示词（见第 9 节）；`openspec init` 也会往此处写入文件 |
| `*.prompt.md` | `.github/prompts/` | 可复用提示词（如"新建业务模块"）。本仓库目前没有这个目录，`openspec init` 可能会创建 |
| 自定义 agent / hooks | `.github/agents/`、`.github/hooks/` | 需要时再用，初期不必 |

**已落地的 6 个 instructions 文件**（2026-11-29）

1. [后端 Python](../.github/instructions/backend.instructions.md)：分层、权限、异步事务、VO、UTC 与独立 Worker。
2. [PC 前端](../.github/instructions/frontend.instructions.md)：只匹配 web 包，页面、请求、组件与样式。
3. [移动端 uni-app](../.github/instructions/mobile.instructions.md)：独立的平台组件、生命周期、请求与构建约定。
4. [测试](../.github/instructions/testing.instructions.md)：后端 pytest、两端 Node 与浏览器 E2E，不把 mock／构建当真实环境验收。
5. [PostgreSQL SQL](../.github/instructions/sql.instructions.md)：完整性与变更安全；表结构变更用手写增量脚本 + 台账（D-03 已定），不使用 alembic。
6. [脚本](../.github/instructions/scripts.instructions.md)：PowerShell／Python 的退出码、路径、危险操作与生成产物保护。

规范是评审与 AI 行为约束，不是自动质量门禁。T-20 选择轻量方案并于 2026-11-30 完成：接入仅检查的 Ruff／Prettier pre-commit，前端语义 lint 暂缓，不把 Prettier 称作 lint；安装与验收见 [playbook §5.2](playbook.md#52-轻量提交门禁t-20)。门禁通过不等于测试或真实环境验收通过。

**使用要点**

- 验证指令是否生效：Copilot Chat 回复的 References 部分会列出被引用的指令文件。每次改完规则，先问一个简单问题确认。
- Copilot 上下文有限，`AGENTS.md` 保持简短，编码规范细则放 `.github/instructions/`，其他说明放 `docs/` 并由 architecture-map 索引。

---

## 6. 目录结构建议

```
mdm_practice/
├── AGENTS.md                      # AI 入口，短而硬
├── .github/
│   ├── instructions/              # 按路径生效的规则（6 个）
│   ├── skills/                    # 地图提示词（3 个）；openspec init 也会写入
│   ├── prompts/                   # 可复用提示词（目前没有，按需创建）
│   └── ...（原有 CI、脚本、测试）
├── openspec/                      # OpenSpec 生成（specs/、changes/），尚未创建
├── docs/
│   ├── architecture-map.md        # 代码地图（Copilot 生成，人审阅）
│   ├── playbook.md                # 方法论本身：流程、模板、踩坑记录
│   ├── vibe-coding-methodology.md # 本文
│   └── vibe-coding-backlog.md     # 待办清单（D-/T- 编号）
├── ruoyi-fastapi-backend/
│   ├── docs/codemap/              # Pyreverse 生成的结构图（dot），入库
│   └── sql/migrations/            # 手写增量 SQL + 台账
└── ...（原有代码）
```

---

## 7. 待决事项

| # | 事项 | 现状与建议 | 状态 |
|---|---|---|---|
| 1 | **MySQL 残留** | 不止 `docker-compose.my.yml`、`Dockerfile.my`、`.env.dockermy.example`、`sql/ruoyi-fastapi.sql`、`ruoyi-fastapi-test/docker-compose.test.my.yml`，还有 `requirements.txt` 里的 asyncmy／PyMySQL，以及 CI（`ci-integration.yml` 等）和测试脚本里的 MySQL 作业与文档引用，另有三处代码适配。完整盘点与建议分批见 backlog D-02。已定：不提前清理，在首次 OpenSpec 变更 remove-mysql-support 中一次解决全部范围（第 8 节）；`AGENTS.md` 已声明仅 PostgreSQL | 待做（范围已定） |
| 2 | **表结构变更方式** | 已定：SQL 增量脚本 + 台账（D-03）。业务表结构变更使用 ruoyi-fastapi-backend/sql/migrations/，按文件名升序执行并在 sys_schema_migration 登记；sql/ruoyi-fastapi-pg.sql 仅用于新库初始化，不作升级脚本重跑。ruoyi db 系列命令与 alembic 一并冻结，保留在底座中，不再使用（含诊断命令），不改造 CLI 接入 SQL 迁移（T-36 已完成）；已有库不依赖 create_all 补列 | **已定** |
| 3 | **冻结区取舍** | 已定（D-04）：`plugins/ai` 归业务区，`vue3/mobile` 归工作区，不冻结。仍待定：Rust 原生插件（`ci-native.yml`、`build_native_plugin.py`）、`cli/tui`、OIDC 身份中心，业务是否使用？不用的先冻结，稳定后再考虑删除（直接删可能牵连测试和 CI） | **部分已定，其余待拍板** |
| 4 | **`.env.*` 是否含真实密钥** | T-18 已审计并模板化后端四份配置：取消原文件跟踪，模板清空 JWT／传输密钥并使用数据库密码占位，Git／镜像排除真实配置，Compose 显式注入。2026-11-30 已复核 T-20 的 Ruff 修复，并重跑全 CI Python 范围 lint／format 及配置隔离相关测试 52 项，全部通过。用户确认仅本机开发／演示；公司电脑权限不允许，本项目暂不采用 Docker，真实 Compose／容器验收不纳入当前范围，未运行且不记为通过，保留既有文件与 CI。未轮换本机旧密钥或重写历史，不可将旧值用于真实部署。详见 [环境配置与密钥安全](../ruoyi-fastapi-backend/docs/environment-secrets.md)，验证结果见 backlog T-18 | **已完成（本机开发／演示范围）** |
| 5 | **web / worker 启动命令** | 已填入 `AGENTS.md`「命令」：Web `ruoyi app run --env=dev`，Worker `ruoyi job worker --env=dev`（另开终端），Web 不执行定时任务（backlog T-01） | **已完成** |
| 6 | **前端检查脚本名** | 已填入 `AGENTS.md`「命令」：PC 端 `format:check`、`test`、`build:prod`；移动端 `format:check`、`test`；两端都没有 lint 脚本（backlog T-02、T-20） | **已完成** |
| 7 | `requirements.txt` 与 `requirements-pg.txt` 的关系 | 两者都以项目自身安装项 `.` 结尾；`requirements-pg.txt` 是完整的独立清单（asyncpg、psycopg2，不含 asyncmy、PyMySQL）；CI 同时安装两者，Windows 原生 E2E 只装后者。本机日常开发该装哪一个、MySQL 驱动是否随清理移除，见 backlog T-19 | 待确认 |

---

## 8. 第一个 OpenSpec 练手：清理 MySQL

作为首次完整走流程的练习，原因：范围明确、机械、容易验证；AI 出错代价低；能先暴露流程摩擦点，再开始真正的业务开发。

- 命令：`/opsx:propose remove-mysql-support`
- 范围：以 backlog D-02 的盘点为准——不止上面待决事项 #1 的文件，还包括依赖、测试编排、CI 与脚本中对 MySQL 和 `.my` 的引用，以及相关文档。已定在本次变更中解决全部范围，含代码兼容分支（动底座）和 asyncmy／PyMySQL；先去掉代码依赖，再移除驱动。
- 验收：文件、依赖、代码、CI、脚本、文档中检索不到 MySQL / `.my` 支持（历史记录类表述除外）；后端测试、`ruoyi-fastapi-test` 的 PG 测试与 CI 通过；Web 与 Worker 在 PostgreSQL 上正常启动；删除 MySQL 专用用例前确认对应的 PG 覆盖仍在。
- 复盘：记录摩擦点（指令是否生效、tasks 粒度、提交习惯），写入踩坑记录。

---

## 9. 让 Copilot 生成 architecture-map 的提示词

三条提示词已落成文件，见 `.github/skills/`（`architecture-map-1-structure`、`architecture-map-2-new-module`、`architecture-map-3-runtime`，各含一份 `SKILL.md`）。

> 其中“新增业务模块步骤清单”这条产出价值最大，是日后 `/new-module` 提示词的原型。

结构图（Pyreverse）的生成见 `ruoyi-fastapi-backend/docs/codemap/README.md`；生成后用它核对 architecture-map，核对方法见 `docs/playbook.md`。

---

## 10. `AGENTS.md` 

以仓库根 AGENTS.md 为准

---

## 11. 让方法论可复用、可迭代

`docs/playbook.md` 只记三件事：

1. **流程**：第 3 节那张表。
2. **模板**：proposal 提示词、验收清单、`/new-module` 提示词。
3. **踩坑记录**（核心）：

   | 现象 | 原因 | 对策（落到具体位置） |
   |---|---|---|
   | AI 重复造了分页工具 | architecture-map 没写 | 在 architecture-map 补上；`AGENTS.md` 强调先查 |
   | ... | ... | ... |

**迭代机制**

- 每次 AI 做错事，加一行记录，对策必须落到具体的地方：改 `AGENTS.md`、加 lint 规则或补测试。
- 每完成 3 到 5 个功能，花 15 分钟回顾，**删掉没用的规则**。规则越少，AI 越容易遵守。
- 方法论稳定后，抽成模板仓库，下个项目直接复制。

---

## 12. 启动清单

- [ ] 清理 MySQL 残留（待决 #1，范围见 backlog D-02，留到第 8 节练手）
- [x] 确认 `.env.*` 是否含密钥（待决 #4，本机开发／演示范围已完成）
- [x] 决定表结构变更方式（待决 #2）
- [ ] 决定冻结区剩余范围：Rust 原生插件、`cli/tui`、OIDC（待决 #3）
- [x] 配好 ruff / pre-commit，确认现有代码能通过（backlog T-20；前端语义 lint 暂缓）
- [x] 按 `ruoyi-fastapi-backend/docs/codemap/README.md` 生成 Pyreverse 结构图并提交
- [x] 用 Copilot 提取启动命令，生成 `architecture-map.md`（三部分均已生成入库；其中的【待确认】项见该文档）
- [x] 创建 `AGENTS.md`
- [x] 建立 6 个 `.github/instructions/` 文件（后端、PC、移动端、测试、SQL、脚本）；完整 E2E 验收仍是独立任务（backlog T-34）
- [ ] `openspec init`，走完"清理 MySQL"练手流程（第 8 节）
- [x] 创建 `docs/playbook.md`（踩坑记录随实践持续追加）
- [ ] 用 demo 模块走一遍新增业务模块清单（backlog T-30）
- [ ] 开始正式业务开发

---

## 附：OpenSpec 与 Copilot 信息来源说明

OpenSpec 命令与目录结构、VS Code 自定义指令文件的支持情况，均整理自 2026-11-18 的公开资料，工具版本更新较快，实际使用前请以官方文档和已安装版本为准。仓库内容最初由用户提供目录树，2026-12-23 复核时又通过 GitHub 连接器读取了部分文件；其中 `src/` 内部结构、部分 CI 工作流脚本内容仍未看到，相关判断标注为"待确认"。
