# Vibe Coding Playbook

适用项目：mdm_practice（基于 RuoYi-FastAPI 整理；后端 FastAPI + PostgreSQL，前端 Vue3）
日常工具：VS Code + GitHub Copilot
目标：**成果可靠、代码人类可读**。
原则：**够用就好、每条都能执行**。项目复杂度不高，不为流程而流程。

## 0. 一页纸总览

| 阶段 | 做什么 | 约束 AI 的"抓手" | 产出 |
|---|---|---|---|
| A. 认知底座 | 让 AI 先懂现有代码 | docs/architecture-map.md + docs/codemap/ | 代码地图（入库） |
| B. 规范 | 约定怎么写 | AGENTS.md + .github/instructions/ | 编码规范 |
| C. 需求 | 变更先写 spec | OpenSpec proposal | openspec/changes/\<id\>/ |
| D. 设计 | 先出方案再动手 | OpenSpec design + tasks | 设计要点 + 任务清单 |
| E. 编码 | 小步实现 | 按 tasks 逐条做，每条一次提交 | 代码 + 提交 |
| F. 测试 | 先验证再合并 | pytest + lint + 手工冒烟 | 通过的检查清单 |
| G. 归档与复盘 | 沉淀到下一轮 | OpenSpec archive + 更新本 playbook | 更新后的文档 |

**一次变更的最短路径**：读地图 → 写 proposal → 拆 tasks → 逐条编码 → 跑检查 → 归档。

## 1. 阶段 A：认知底座（代码地图）

**目的**：AI 不必每次重读全仓库；在现有框架内开发，不重复造轮子。

### 1.1 分工

| 文件 | 来源 | 记录什么 | 用途 |
|---|---|---|---|
| docs/architecture-map.md | Copilot 生成，人工审阅 | 约定和判断：目录职责、可复用能力、新增模块清单 | AI 的日常入口 |
| ruoyi-fastapi-backend/docs/codemap/ | Pyreverse 机械生成，入库 | 结构事实：类、继承、包依赖 | 核对 architecture-map；按需补充查询 |
| 本节（1.2） | 人工维护 | 核对方法与已知局限 | 审阅时对照执行 |

生成命令、目录结构、更新规则都在 ruoyi-fastapi-backend/docs/codemap/README.md（按模块记录源码提交和生成日期），本 playbook 不重复。

### 1.2 结构图核对：用 Pyreverse 产物校验 architecture-map

本节只写**怎么核对**。

#### 1.2.1 何时核对

- architecture-map 初稿生成后，人工审阅时核对一次。
- 底座或 module_admin 的结构有较大改动、architecture-map 随之更新后，抽查相关部分。

#### 1.2.2 第一步：确认图没过期

核对前先确认要用的那个模块的图对应当前代码。方法见 docs/codemap/README.md 的"检查产物是否过期"：

```powershell
# 在 ruoyi-fastapi-backend 目录；<sha> 取自 README 生成信息表
$sha = '<sha>'
git diff --name-status --diff-filter=ADR $sha..HEAD -- module_admin
git diff --stat $sha..HEAD -- module_admin
```

第一条有输出，先重新生成再核对。

#### 1.2.3 第二步：核对清单

每张图只覆盖该次分析的模块，对分析范围之外的依赖通常不会画出（以实际生成的图为准）。所以下面只列单个模块的图能回答的问题。

| # | 核对项 | 看哪张图 | 发现不一致时 |
|---|---|---|---|
| 1 | architecture-map 列出的类和文件，图里是否都存在；图里的主要类，architecture-map 是否漏写 | classes_\<模块\> | 补进 architecture-map，或将条目标【待确认】 |
| 2 | 模块内分层依赖是否单向：controller → service → dao → entity | packages_admin 等 | 记入第 10 节踩坑记录；视情况修代码，或更正 architecture-map 的描述 |
| 3 | 是否出现明显的循环依赖 | packages_\<模块\> | 记入第 10 节踩坑记录，必要时单独走 OpenSpec |
| 4 | "新增业务模块清单"里写的文件和目录是否真实存在：Python 文件在样板模块（post）里用临时图核对；SQL、前端、测试等非 Python 路径临时图看不到，用 git ls-files 或 Test-Path 核对 | 临时图（见 1.2.4）；非 Python 路径用 git ls-files / Test-Path | 更正清单 |

第 4 项中非 Python 路径的核对示例（PowerShell，在仓库根目录执行，路径取自清单）：

```powershell
Test-Path ruoyi-fastapi-frontend/vue3/web/src/api/system/post.js
git ls-files ruoyi-fastapi-test/system/test_post_management.py
```

文件存在只说明路径对，清单里的行号锚点和代码细节仍需人工抽查。

核对完后，把结论写回 architecture-map：确认的去掉【待确认】，有误的更正。

**跨模块规则已定（D-01，2026-11-29）**：现有系统管理能力作为二次开发可复用的平台底座；**新增代码**不得新增底座反向依赖业务模块的关系（含修改已有文件时新增的依赖）。既有 6 类关系保留为[已知宿主/装配依赖例外](architecture-map.md#已知宿主装配依赖例外d-01)，不为此重构历史代码，也不授权复制或扩大例外。单模块图不能证明全库单向依赖；跨模块检查方法、动态导入核对与冻结区依赖检查仍由 backlog T-23 另起专题，未接入自动门禁。

#### 1.2.4 临时细粒度图（不入库）

核对第 4 项需要只含 post 一个模块的图，不属于 docs/codemap/ 的模块级产物。放到 ruoyi-fastapi-backend/docs/_generated/ 并加入 .gitignore。写法取决于 .gitignore 放在哪一层（含中间斜杠的规则只相对该 .gitignore 所在目录匹配）：

- 仓库根 .gitignore：`ruoyi-fastapi-backend/docs/_generated/`
- ruoyi-fastapi-backend 下的 .gitignore：`docs/_generated/`

加完后用 `git check-ignore -v ruoyi-fastapi-backend/docs/_generated/classes_post.dot` 验证能命中；生成临时图后 `git status --porcelain` 不应再出现该目录。

**运行环境**：用 PowerShell（命令行尾的反引号只在 PowerShell 里是续行符，cmd 里无效），在 ruoyi-fastapi-backend 目录执行，先激活项目虚拟环境。pyreverse 随 pylint 安装，`pyreverse --version` 能输出才算可用；提示"不是内部或外部命令"时，先确认已激活虚拟环境、`python -m pip show pylint` 有输出。这些目录没有 \_\_init\_\_.py，必须显式列出文件并加 --source-roots .（与 generate.ps1 的做法一致，原因见 docs/codemap/README.md）。文件路径是示例，按实际调整：

```powershell
pyreverse -o dot -p post -d .\docs\_generated --source-roots . `
  module_admin\controller\post_controller.py `
  module_admin\service\post_service.py `
  module_admin\dao\post_dao.py `
  module_admin\entity\do\post_do.py `
  module_admin\entity\vo\post_vo.py
```

输出格式用 dot，与 generate.ps1 一致（mmd 不再使用）。PATH 里找不到 pyreverse 命令、但 pylint 已安装时，可用 `python -c "from pylint import run_pyreverse; run_pyreverse()"` 代替命令名，后面的参数不变。

图太大时加 -k（只显示类名）。不要加 -A、-S，它们会扩大图。选项含义以 pyreverse --help 为准。

#### 1.2.5 已知局限

- FastAPI 的 Depends、装饰器、路由注册、动态导入属于间接依赖，图里看不到。
- SQLAlchemy 2.0 的 Mapped[...] 注解字段可能显示不全，字段级别不可靠，只核对类与类的关系。
- 图只反映静态 import 和继承关系，不反映运行时行为。
- 需要调用链时，改用调用图类工具（如 CodeGraph），并在分支上先试。

### 1.3 地图的使用规则（给 AI 的）

- 开发前先读 docs/architecture-map.md，**先找已有能力，找不到再新增**。
- 新增代码要放进地图中已有的分区；确需新分区，必须在 proposal 里说明。
- 地图与代码不一致时，**以代码为准**，并在任务里加一条"更新地图"。

## 2. 阶段 B：编码规范

规范放在 AGENTS.md 和 .github/instructions/ 两处，别写太长，AI 和人都要能一眼看完。

### 2.1 AGENTS.md + .github/instructions/（不另建 copilot-instructions.md）

- **AGENTS.md**（仓库根）：AI 的唯一常驻指令，保持精简。
- **.github/instructions/**：分域编码规范细则，目前 6 份：backend、frontend、mobile、testing、sql、scripts（均为 \*.instructions.md），由 AGENTS.md 指向。
- 不再建 .github/copilot-instructions.md：它与 AGENTS.md 同属常驻规则，两份会重复和冲突（D-05）。

AGENTS.md 建议包含：

- 技术栈与版本：FastAPI、PostgreSQL、Vue3（只保留 Vue3）。
- 开工前必读：docs/architecture-map.md、openspec/ 中当前变更。
- 硬规则（≤10 条），示例：
  - 先复用 common / utils 等已有能力，禁止重复造轮子。
  - **新增代码**不得新增底座反向依赖业务模块的关系；既有宿主/装配依赖只按 D-01 登记例外保留，不复制或扩大。
  - web 进程与 job worker 的代码、线程/进程边界不得混用。
  - 一次只做 tasks.md 里的一条任务。
  - 不确定时先问，不要猜。
  - 改动必须附带或更新测试。

### 2.2 规范细则应覆盖的主题（写在 .github/instructions/ 下）

细则已写入对应的 instructions 文件；下表列出建议覆盖的主题，具体内容以这些文件为准（后端和数据库相关主题主要见 backend.instructions.md、sql.instructions.md 与 sql/migrations/README.md），不在本表重复：

| 主题 | 要点 |
|---|---|
| 命名 | 模块、函数、变量、数据库表/字段的命名风格 |
| 分层 | controller → service → dao/entity 的职责边界 |
| 注释与文档 | 公共函数写 docstring；复杂逻辑写"为什么"而非"做什么" |
| 错误处理 | 统一异常与返回结构，沿用现有风格 |
| 数据库 | 增量 SQL 脚本 + sys_schema_migration 台账（D-03）、PostgreSQL 注意点 |
| 可读性 | 函数长度、嵌套深度、魔法值处理 |

本项目已有的自动检查是后端 Ruff 和两端 Prettier（没有 eslint、前端语义 lint 暂缓，见 §5.2）：**把工具配置当作规范的一部分**，能自动检查的不靠人记。

不单独建 docs/conventions.md（D-06）；需要"给人看的汇总版"时再建。

## 3. 阶段 C/D：需求与设计（OpenSpec）

用 [OpenSpec](https://github.com/Fission-AI/OpenSpec) 把"要做什么"变成可审阅的文字，再让 AI 写代码。

### 3.1 初始化（一次性）

```powershell
npm install -g @fission-ai/openspec@latest   # 以官方文档为准
openspec init                                # 选择 GitHub Copilot 等所用工具
```

具体命令与 Copilot 集成方式，以 openspec --help 和官方文档为准。

init 会往 `.github/` 写入文件，而 `.github/skills/` 下已有三个地图提示词目录（architecture-map-1-structure、-2-new-module、-3-runtime）：init 后先看 `git diff`，确认它们和 AGENTS.md 没被覆盖或改动。

### 3.2 一次变更的流程

- **Proposal**：让 AI 起草 openspec/changes/\<change-id\>/proposal.md，写清：
  - 为什么做（背景）、做什么（范围）、**不做什么**。
  - 涉及哪些模块（对照 architecture-map）。
- **Spec delta**：写清行为变化（新增/修改/删除的需求与场景）。
- **Design（可选）**：只有"涉及数据库变更 / 跨模块 / 新依赖"才写。
- **Tasks**：拆成可独立提交的小任务清单（tasks.md），每条 ≤ 半天工作量。
- **人工评审**：你确认 proposal 和 tasks 后才进入编码。
- 完成后 **archive**，让 spec 沉淀为项目的"当前事实"。

### 3.3 Proposal 评审清单（你来把关）

- [ ] 范围清楚，有"不做什么"
- [ ] 能复用的已有能力都复用了
- [ ] 不破坏分层 / 依赖方向
- [ ] 涉及数据库变更的，迁移方案明确
- [ ] tasks 足够小、可验证

小改动（改文案、修明显 bug）可跳过 OpenSpec，直接走"轻量路径"（见第 7 节）。

## 4. 阶段 E：编码

### 4.1 给 AI 下指令的模板

```
任务：<tasks.md 中的第 N 条>
上下文：先读 docs/architecture-map.md 和 openspec/changes/<id>/
要求：
- 只做这一条，不顺手改别的
- 优先复用现有能力：<列出你知道的>
- 改动文件范围：<目录/文件>
- 完成后列出：改了哪些文件、为什么、如何验证
```

### 4.2 编码纪律

- **一条任务一次提交**，提交信息说明对应的 change-id 与任务。
- AI 一次改动过大（跨很多文件）→ **回退，重新拆小**。
- 先让 AI 说计划，再让它动手；计划不对就在计划阶段纠正。
- 读 diff：**你必须能看懂每一处改动**，看不懂就让 AI 解释或重写得更简单。

## 5. 阶段 F：测试与验收

每条任务/每次变更合并前，过一遍：

| 检查项 | 命令/方式 | 说明 |
|---|---|---|
| 单元/接口测试 | pytest（路径按项目实际） | 新逻辑必须有测试 |
| 静态检查 | 后端 `ruff check .`；两端 `pnpm run format:check`（没有 eslint／lint 脚本）；提交前 pre-commit（§5.2） | 无新增告警 |
| 启动冒烟 | 启动后端 + 前端，走一遍改动涉及的页面/接口 | 手工确认 |
| 定时任务 | 若改动涉及 job worker，单独启动 worker 验证 | web 与 worker 是分开的 |
| 地图一致性 | 结构有变化时，重新生成 pyreverse 产物并更新 README，再按 1.2 核对 | 见 1.2 |

让 AI 先写测试（或先写验收场景）再写实现，对"可靠性"帮助最大。

### 5.1 本机环境与验证清单

换机器、重装环境或新人上手时按下面检查；工作目录相对仓库根目录，每项都以“能看到什么”为通过标准。

**环境准备（只做一次）**：本机有可用的 PostgreSQL 和 Redis，数据库用 `ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql` 在**空库**上初始化（该脚本含 drop table，不能对已有数据的库重跑）；`ruoyi-fastapi-backend/.env.dev.local` 里放好 `DB_SOURCES`（格式见 `ruoyi-fastapi-backend/docs/local_postgresql.md`，该文件不提交）；在 `ruoyi-fastapi-backend` 下创建并激活虚拟环境，安装 `requirements-pg.txt` 与 `requirements-test.txt`（两个 requirements 文件的关系仍待确认，见 backlog T-19）。

**pnpm / node 不在系统 PATH 时**：每个新打开的 PowerShell 先执行一次（关闭终端后需重新设置；pnpm.cmd 创建后一直保留，需要重设的只有 PATH）。下面是作者本机的工具目录，换机器要改成自己的路径：

```powershell
$env:PATH = 'C:\Projects\.mdm-tools\node_modules\pnpm\bin;C:\Projects\.mdm-tools\node_modules\node\bin;' + $env:PATH
```

| # | 检查项 | 做法 | 通过标准 |
|---|---|---|---|
| 1 | Web 与 Worker 分别启动 | 两个终端，都在 `ruoyi-fastapi-backend` 下激活同一虚拟环境：`ruoyi app run --env=dev`；`ruoyi job worker --env=dev` | 两个进程都不报错退出；Worker 取得租约并完成首次同步后才算就绪，进程存活不等于就绪 |
| 2 | 定时任务链路 | 后台“系统监控 → 定时任务”，对种子任务“系统默认（无参）”点“执行一次”；不要点 `purge_recycle_bin`，它会真实删除文件 | 运行记录变为 success，Worker 终端有任务输出和“执行成功”日志 |
| 3 | 后端测试 | 在 `ruoyi-fastapi-backend` 下：`python -m pytest <测试路径> -q`，或 `ruoyi dev test <测试路径> -q` | 测试通过；合并前再跑 CI 常规集合（命令见 AGENTS.md「命令」） |
| 4 | 前端检查 | 先设置 PATH，再在 `ruoyi-fastapi-frontend/vue3/web`、`vue3/mobile` 下执行 `pnpm run format:check`、`pnpm run test`（PC 另有 `pnpm run build:prod`） | 全部通过；两端都没有 lint 脚本 |
| 5 | 业务任务白名单 | `git grep -n "JOB_WHITE_LIST" -- ruoyi-fastapi-backend` | 定义处为 `JOB_WHITE_LIST = ['module_task']`；业务任务写在 `module_task/` 下即可，无需改底座 |

某项失败时，先分清是环境缺依赖、文档过期还是代码问题，再决定改哪里；值得记录的写进第 10 节。

### 5.2 轻量提交门禁（T-20）

2026-11-29 用户确认：**不增加 ESLint，前端语义 lint 暂缓**；复用 Ruff 0.17.1／两端 Prettier 3.9.10，增加 pre-commit 4.7.0。配置在 [.pre-commit-config.yaml](../.pre-commit-config.yaml)，不降低全局规则，不自动修复文件。2026-11-30 按该轻量方案完成（backlog T-20）。

- 四个 hook 只检查提交涉及的 Python／PC／移动端文件；不在提交钩子中跑 pytest、构建或 E2E，完整检查仍由 CI 执行。
- Ruff 由 [环境定位脚本](../.github/scripts/check_ruff.py) 选择已有解释器，不要求 Git GUI 继承终端激活状态：优先显式 `MDM_HOOK_PYTHON`，否则依次检查活动虚拟环境、后端 .venv-pg313、.venv、当前 Python，选择已安装 Ruff 的环境；显式指定无效时失败，不静默回退。版本由后端 requirements-pg 与 CI requirements 固定；两端 Prettier 使用各包 node_modules 中的既有依赖。
- [Prettier 执行器](../.github/scripts/check_prettier.mjs) 在目标包目录调用本地 Prettier，复用配置和忽略规则，保留非零退出码；空格路径不经 shell 解释，拒绝跨包路径。`--ignore-unknown` 只跳过 Prettier 不支持的文件类型，不忽略可解析文件的格式错误。
- 首次安装钩子须激活后端虚拟环境；日常 Git GUI 提交无需激活，但须有可启动的 Python、Node 以及已安装的项目依赖。终端检查仍按 §5.1 设置 Node／pnpm PATH。缺依赖应修环境，不用 `--no-verify` 绕过门禁。

首次安装（仓库根目录，Python 已来自后端虚拟环境）：安装更新后的测试依赖，然后安装本仓库钩子并做全量验证。

```powershell
python -m pip install -r ruoyi-fastapi-backend/requirements-test.txt
if ($LASTEXITCODE -ne 0) { throw '测试依赖安装失败' }
python -m pre_commit validate-config
if ($LASTEXITCODE -ne 0) { throw '提交门禁配置无效' }
python -m pre_commit install
if ($LASTEXITCODE -ne 0) { throw '提交钩子安装失败' }
python -m pre_commit run --all-files
if ($LASTEXITCODE -ne 0) { throw '提交门禁检查失败' }
```

日常 `git commit` 自动检查暂存文件；`python -m pre_commit run` 可手动检查暂存文件，`--all-files` 检查 Git 已跟踪文件（不包含尚未暂存的新文件）。检查失败会阻止提交且不会自动改写代码；只针对报告文件修复，再重新暂存、复验。切换／删除虚拟环境后应重新运行 `python -m pre_commit install`，避免钩子保留旧解释器；回退用 `python -m pre_commit uninstall`，不要删除已有其他钩子。

**本次验证与限制**：

| 范围 | 结果 |
|---|---|
| 初始 Ruff | lint 25 项告警、格式 11 个文件不通过；PC／移动端格式均通过 |
| 修复后 Ruff | 与 CI 相同范围（后端、E2E 测试目录、CI 脚本／测试）lint 与格式均通过 |
| 本机 pre-commit | 已安装；四项 `--all-files` 检查通过 |
| 门禁测试 | Node 执行器 8 项、CI pytest 83 项通过（这是新增 Ruff 环境定位脚本测试之前的数字；其后 CI pytest 为 94 项，见下文"提交门禁修复验证"。两个数字相差的原因是我的推断，未核对测试清单【待确认】） |
| 前端 | PC／移动端 format:check、test 与 PC build:prod 均通过；未增加或执行语义 lint |
| 后端相关回归 | 首轮 792 通过、2 失败；用户追加批准修复后，config、CLI job、job service、identity（排除 browser／native／integration）795 项全部通过，包含新增释放异常路径测试 |
| Web／Worker 启动 | 前几次因 Redis 超时失败；2026-11-30 用户重启 Redis 后复验通过：Web 三个接口 HTTP 200，Worker 初始任务加载成功、健康状态 leader、租约与健康 TTL 均为 53 秒且 owner 一致，进程保持运行 |
| 未运行 | 全后端 CI 常规测试集合、浏览器 E2E、真实远程 CI；无新增业务／表结构，按改动模块回归，未将本机门禁结果当作完整验收 |

首轮两项失败为原有源码／测试契约差异，当时涉及文件与 HEAD 的 AST 结构比较一致。用户随后追加批准两处底座小修复，保留失败断言并补充异常信息验证：

1. [应用租约测试](../ruoyi-fastapi-backend/tests/config/test_application_leader.py) 要求释放期间保留 `_redis`，旧 [close 实现](../ruoyi-fastapi-backend/config/application_leader.py) 提前清空引用；现改为释放尝试后的 finally 清理引用，释放失败仍传播原异常，新增测试同时验证清理和重复关闭。
2. [调度租约测试](../ruoyi-fastapi-backend/tests/config/test_scheduler_lease_guard.py) 要求领取后 Redis 异常转换为 RuntimeError；[执行器](../ruoyi-fastapi-backend/config/scheduler/executors.py) 现统一生成含原错误信息的 RuntimeError，仍禁止业务调用、记录失败终态，未改变领取／租约检查次数。

两项代码失败已修复；2026-11-30 Redis 恢复后的真实启动验证也已通过，T-20 按用户确认的轻量方案完成。前端语义 lint 按用户决策暂缓，不作为本轻量方案的隐含已完成项；不将本次验收扩大为全后端测试、E2E 或全部插件可用。

**2026-11-30 启动重试**：按用户要求再次运行既有 Web／Worker 任务（Python 3.13、`--env=dev`）；两者仍报 `Timeout connecting to server`。使用同一配置的只读 Redis PING 也连接超时，HTTP `/docs` 不可用，无法读取租约／健康状态，未达到启动验收条件。本次失败 Web 进程树已清理；未改代码、连接配置或数据库／Redis 服务。仅重试启动与更新记录，未重跑上表已通过的 Ruff／pytest／前端检查及构建。

**2026-11-30 Redis 重启后复验**：用户重启服务后，同配置 PING 成功（约 1.12 秒）；启动既有 Web／Worker 任务，`/docs`、`/openapi.json`、`/captchaImage` 均 HTTP 200。Worker 日志确认获得调度锁、初始任务加载完成；只读检查健康状态 leader、PID 27812 为活跃进程、租约／健康 TTL 均 53 秒、owner 一致。两进程保留运行，未手动提交任务、修改代码或连接配置。Web 日志提示 AI 插件缺少 Python 依赖且 enabled=none，AI 插件未通过可用性验收；未擅自安装插件依赖，不影响本次平台启动验证。仅更新记录，未重跑既有代码测试与构建。

**源码／测试改动文件清单**（除上述两处追加修复及补测试，其余仅格式、导入、测试常量和有理由的局部 noqa）：

- 应用／数据库：[application_leader](../ruoyi-fastapi-backend/config/application_leader.py)、[database](../ruoyi-fastapi-backend/config/database.py)。
- 调度：[client](../ruoyi-fastapi-backend/config/scheduler/client.py)、[lease](../ruoyi-fastapi-backend/config/scheduler/lease.py)、[manager](../ruoyi-fastapi-backend/config/scheduler/manager.py)、[resources](../ruoyi-fastapi-backend/config/scheduler/resources.py)、[worker](../ruoyi-fastapi-backend/config/scheduler/worker.py)、[executors](../ruoyi-fastapi-backend/config/scheduler/executors.py)。
- 身份中心：[runtime_service](../ruoyi-fastapi-backend/module_identity/service/runtime_service.py)。
- 测试：[scheduler_helpers](../ruoyi-fastapi-backend/tests/scheduler_helpers.py)、[application_leader](../ruoyi-fastapi-backend/tests/config/test_application_leader.py)、[database_ssl](../ruoyi-fastapi-backend/tests/config/test_database_ssl.py)、[scheduler_leader_lease](../ruoyi-fastapi-backend/tests/config/test_scheduler_leader_lease.py)、[scheduler_lease_guard](../ruoyi-fastapi-backend/tests/config/test_scheduler_lease_guard.py)、[CLI job](../ruoyi-fastapi-backend/tests/cli/runtime/test_job.py)、[job_service](../ruoyi-fastapi-backend/tests/module_admin/service/test_job_service.py)。

局部例外只保留必须逐个清理子进程的 PERF203、调度关闭流程的 PLR0912／PLR0915、完整事务时间线测试的 PLR0915，以及延迟导入测试的 PLC0415；没有新增全局 ignore、跳过或删除测试，不作模块移动或依赖重构，无需重生成 codemap。

**门禁／配套文件清单**：

- 配置与执行器：[.pre-commit-config.yaml](../.pre-commit-config.yaml)、[check_prettier.mjs](../.github/scripts/check_prettier.mjs)。
- Git GUI 环境修复：[check_ruff.py](../.github/scripts/check_ruff.py)、[test_ruff_hook.py](../.github/tests/test_ruff_hook.py)；修复系统 Python 未安装 Ruff 时的失败，不向系统 Python 安装依赖。
- 门禁测试与 CI：[test_prettier_hook.mjs](../.github/tests/test_prettier_hook.mjs)、[test_ci_contracts.py](../.github/tests/test_ci_contracts.py)、[ci-quality.yml](../.github/workflows/ci-quality.yml)。
- 固定开发依赖：[CI requirements](../.github/requirements.txt)、[后端 requirements-test](../ruoyi-fastapi-backend/requirements-test.txt)。
- 文档：[AGENTS.md](../AGENTS.md)、[playbook.md](playbook.md)、[vibe-coding-backlog.md](vibe-coding-backlog.md)、[vibe-coding-methodology.md](vibe-coding-methodology.md)。

**提交门禁修复验证**：系统 Python 无 Ruff 的原错误已复现；新定位脚本在同一系统 Python 下检查通过，CI pytest 94 项通过，改动 Python 的 Ruff lint／format 通过。未激活虚拟环境的全量门禁在限制并发后四项通过，两个 Ruff 钩子使用 `require_serial: true`，避免文件分批时同时启动多个环境探测进程。修复发生在原改动已暂存之后，提交前须重新暂存本次修改的门禁配置、脚本、测试与文档，否则 Git 仍会检查旧暂存版本；无需使用 `--no-verify`。

## 6. 阶段 G：归档与迭代本 playbook

每完成一次变更，花 5 分钟复盘：

- openspec archive，让 spec 进入"当前事实"。
- 地图是否需要更新？（architecture-map / codemap）
- AI 这次犯了什么重复性错误？→ 在**第 10 节踩坑记录**追加一行，并**提炼成一条规则**，加到 AGENTS.md 或 .github/instructions/ 下对应的文件。
- 本 playbook 的哪一步太重/太轻？→ 直接修改，并在文末"变更记录"加一行。

playbook 的演进原则：**只有"实际踩过的坑"才值得写成规则**。

## 7. 轻量路径 vs 完整路径

| 变更类型 | 路径 |
|---|---|
| 文案、样式微调、明显 bug | 轻量：读地图相关部分 → 直接改 → 过检查 → 提交 |
| 单模块内的小功能 | 标准：简短 proposal + tasks → 编码 → 检查 → archive |
| 新业务模块 / 跨模块 / 改库表 / 新依赖 | 完整：proposal + design + tasks，评审后再编码 |

## 8. 目录约定速查

```
AGENTS.md                        # AI 唯一常驻指令（仓库根）
.pre-commit-config.yaml          # 提交门禁（§5.2）
.github/
  instructions/                  # 分域编码规范（6 份）
    backend / frontend / mobile / testing / sql / scripts .instructions.md
  skills/                        # 三个地图提示词（architecture-map-1/2/3-*）
  scripts/、tests/、workflows/   # 门禁脚本、CI 契约测试、CI 工作流（继承自上游并有增改）
docs/
  playbook.md                    # 本文件
  architecture-map.md            # Copilot 生成的架构地图
  vibe-coding-methodology.md     # 方法论
  vibe-coding-backlog.md         # 待办清单（D-/T- 编号）
ruoyi-fastapi-backend/
  docs/codemap/                  # pyreverse 产物（入库）+ README.md + generate.ps1
  docs/_generated/               # 临时细粒度图（.gitignore，不入库）
  sql/migrations/                # 手写增量 SQL + 台账（README.md 含规则）
ruoyi-fastapi-test/              # 浏览器 E2E
openspec/                        # 尚未创建；init 后出现
  specs/                         # 当前事实
  changes/                       # 进行中的变更
```

## 9. 待办（落地顺序建议）

待办以 docs/vibe-coding-backlog.md 为准，这里只列落地顺序。

- [x] 评估并补全 docs/architecture-map.md（业务模块清单、启动命令与定时任务）：三部分均已生成入库，其中的【待确认】项见地图
- [x] 完成各模块 pyreverse 产物并更新 docs/codemap/README.md
- [x] 补齐 .github/instructions/ 下缺少的编码规范（现有 6 份）
- [ ] 清理 MySQL 前先定范围（backlog D-02），再 openspec init，用"清理 MySQL"完整跑通一遍流程（backlog T-21）
- [ ] 用 demo 模块走一遍新增业务模块清单（backlog T-30）
- [ ] 设计跨模块依赖检查方法（backlog T-23；D-01 已定）：检查新增反向依赖，并区分已登记的既有宿主/装配例外；冻结区依赖检查另行纳入，结论回写本文

## 10. 踩坑记录

**记录规则**

- 只记实际踩过的坑；首批使用后补充。
- AI 犯了值得记录的错误时，AGENTS.md 会提示你追加；你确认后在下表加一行。
- **对策必须落到具体位置**：改 AGENTS.md、改 .github/instructions/ 下的某个文件、加 lint 规则、补测试、或更新 architecture-map。写不出具体位置的先不记。
- 第 1.2 节 Pyreverse 核对中发现的问题也记在这里，类别填"Pyreverse"。

| 类别 | 现象 | 原因 | 对策（落到具体位置） |
|---|---|---|---|
| 提交门禁 | 终端检查通过，Git GUI 提交报 No module named ruff | language: system 的 python 命令继承 GUI PATH，不继承终端的虚拟环境激活 | .github/scripts/check_ruff.py 定位已有 Ruff 环境，.github/tests/test_ruff_hook.py 覆盖未激活／回退／错误路径；不通过全局安装或跳过 hook 掩盖问题 |
| Pyreverse | pyreverse 报 Failed to import module \_\_init\_\_ | 后端多数目录没有 \_\_init\_\_.py，是命名空间包，不能直接传目录 | 传 .py 文件列表并加 --source-roots .，统一用 ruoyi-fastapi-backend/docs/codemap/generate.ps1 |
| Pyreverse | 运行 pyreverse 提示"不是内部或外部命令"；命令还是在 cmd 里执行的 | 未激活装有 pylint 的虚拟环境，或 pylint 未安装；cmd 不识别行尾反引号续行 | 用 PowerShell 并激活虚拟环境，`pyreverse --version` 验证（已写入 §1.2.4） |
| Pyreverse | 临时图输出目录 docs/_generated/ 在 git status 里显示为 ?? 未跟踪 | .gitignore 未加入该目录，或规则写法与 .gitignore 所在层级不匹配 | 按 §1.2.4 的两种写法之一补进 .gitignore，用 git check-ignore -v 验证。已解决：根 .gitignore 含 `ruoyi-fastapi-backend/docs/_generated/`，现有临时图命中该规则且未被跟踪（backlog T-31） |
| Pyreverse | codemap/README.md 的"Pyreverse 版本"列显示 pyreverse is included in pylint: | `pyreverse --version` 的第一行是该提示，版本信息在第二行（pylint 4.1.4），旧写法取了第一行 | 已解决：generate.ps1 改为筛选以 `pylint ` 开头的行，README 的版本列已更新（backlog T-32） |

## 变更记录

| 日期 | 变更 |
|---|---|
| 2026-11-26 | 初版 |
| 2026-11-26 | 1.1–1.2 合并 playbook-pyreverse-section.md（Pyreverse 核对方法），生成命令统一指向 docs/codemap/README.md |
| 2026-11-28 | 新增第 10 节"踩坑记录"（统一入口）；原 1.2.6 的 Pyreverse 踩坑条目迁入第 10 节，并删除 1.2.6；1.2.3 与第 6 节的引用同步改为第 10 节 |
| 2026-11-28 | 按 D-05（不建 copilot-instructions.md）修改：§0 阶段 B、§2.1、§6、§8、§9 改为 AGENTS.md + .github/instructions/ |
| 2026-11-28 | 按 D-06（不建 docs/conventions.md）修改：§2 开头、§2.2、§8、§9、§10 中的 conventions.md 引用已删除或改指向 .github/instructions/ |
| 2026-11-29 | §1.2.3 第 4 项补充：非 Python 路径（SQL、前端、测试）用 git ls-files 或 Test-Path 核对，并加示例命令；起因是地图第 2 分区含大量 Python 以外的路径，临时图覆盖不到 |
| 2026-11-29 | §1.2.4 补 .gitignore 的两种写法与 git check-ignore 验证、PowerShell 和虚拟环境的运行说明、PATH 找不到 pyreverse 时的替代调用；第 10 节新增 3 条 Pyreverse 踩坑（命令找不到、_generated/ 未被忽略、README 版本列取错行） |
| 2026-11-29 | 新增 §5.1“本机环境与验证清单”（含本机 pnpm / node 的 PATH 设置）；起因是首次验证 Web、Worker、pytest 与前端检查时，架构地图里没有对应的验证步骤 |
| 2026-11-29 | D-01 按建议确定：现有系统管理能力按可复用的平台底座看待，6 类既有关系登记为已知宿主/装配依赖例外，规则约束新增代码不得新增反向依赖；§1.2.3 与 §9 同步，跨模块检查方法 T-23 仍待办 |
| 2026-11-29 | T-20 选择轻量 Ruff／Prettier pre-commit，§5.2 记录安装、环境要求、基线修复及验证；前端语义 lint 暂缓，后端两项原有契约失败经追加批准修复，795 项回归通过；真实启动因 Redis 超时阻塞，未标整体完成 |
| 2026-11-30 | Redis 重启后 Web／Worker 启动复验通过，T-20 按轻量方案完成（§5.2 已更新） |
| 2026-12-01 | 整体复核修订：§2.1／§2.2 改为现有 6 份 instructions 并指向各文件；§3.1 补 openspec init 与 .github/skills 的注意事项；§5 静态检查项按实际工具改写；§5.2 理顺文件清单与"提交门禁修复验证"的顺序，标注 CI pytest 83／94 项的差异；§8 目录速查与 §9 待办按现状更新；§10 的临时图忽略、Pyreverse 版本列两条踩坑改为已解决（T-31、T-32 已完成） |
