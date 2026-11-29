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
- **.github/instructions/**：分域编码规范细则（目前有 backend.instructions.md、frontend.instructions.md），由 AGENTS.md 指向。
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

按需补充，建议至少覆盖：

| 主题 | 要点（待项目确认后填写） |
|---|---|
| 命名 | 模块、函数、变量、数据库表/字段的命名风格 |
| 分层 | controller → service → dao/entity 的职责边界 |
| 注释与文档 | 公共函数写 docstring；复杂逻辑写"为什么"而非"做什么" |
| 错误处理 | 统一异常与返回结构，沿用现有风格 |
| 数据库 | 迁移/DDL 管理方式、PostgreSQL 注意点 |
| 可读性 | 函数长度、嵌套深度、魔法值处理 |

如果项目已有 lint/格式化工具（如 ruff / black / eslint），**把工具配置当作规范的一部分**，能自动检查的不靠人记。

不单独建 docs/conventions.md（D-06）；需要"给人看的汇总版"时再建。

## 3. 阶段 C/D：需求与设计（OpenSpec）

用 [OpenSpec](https://github.com/Fission-AI/OpenSpec) 把"要做什么"变成可审阅的文字，再让 AI 写代码。

### 3.1 初始化（一次性）

```powershell
npm install -g @fission-ai/openspec@latest   # 以官方文档为准
openspec init                                # 选择 GitHub Copilot 等所用工具
```

具体命令与 Copilot 集成方式，以 openspec --help 和官方文档为准。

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
| 静态检查 | ruff / eslint 等（按项目实际） | 无新增告警 |
| 启动冒烟 | 启动后端 + 前端，走一遍改动涉及的页面/接口 | 手工确认 |
| 定时任务 | 若改动涉及 job worker，单独启动 worker 验证 | web 与 worker 是分开的 |
| 地图一致性 | 结构有变化时，重新生成 pyreverse 产物并更新 README，再按 1.2 核对 | 见 1.2 |

让 AI 先写测试（或先写验收场景）再写实现，对"可靠性"帮助最大。

### 5.1 本机环境与验证清单

换机器、重装环境或新人上手时按下面检查；工作目录相对仓库根目录，每项都以“能看到什么”为通过标准。

**环境准备（只做一次）**：本机有可用的 PostgreSQL 和 Redis，数据库用 `ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql` 在**空库**上初始化（该脚本含 drop table，不能对已有数据的库重跑）；`ruoyi-fastapi-backend/.env.dev.local` 里放好 `DB_SOURCES`（格式见 `ruoyi-fastapi-backend/docs/local_postgresql.md`，该文件不提交）；在 `ruoyi-fastapi-backend` 下创建并激活虚拟环境，安装 `requirements-pg.txt` 与 `requirements-test.txt`。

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
.github/
  instructions/                  # 分域编码规范
    backend.instructions.md
    frontend.instructions.md
docs/
  playbook.md                    # 本文件
  architecture-map.md            # Copilot 生成的架构地图
ruoyi-fastapi-backend/
  docs/codemap/                  # pyreverse 产物（入库）+ README.md + generate.ps1
  docs/_generated/               # 临时细粒度图（.gitignore，不入库）
openspec/
  specs/                         # 当前事实
  changes/                       # 进行中的变更
```

## 9. 待办（落地顺序建议）

- [ ] 评估并补全 docs/architecture-map.md（业务模块清单、启动命令与定时任务）
- [ ] 完成各模块 pyreverse 产物并更新 docs/codemap/README.md
- [ ] 补齐 .github/instructions/ 下缺少的编码规范（测试、SQL 等）
- [ ] openspec init，用一个小需求完整跑通一遍流程
- [ ] 设计跨模块依赖检查方法（backlog T-23；D-01 已定）：检查新增反向依赖，并区分已登记的既有宿主/装配例外；冻结区依赖检查另行纳入，结论回写本文

## 10. 踩坑记录

**记录规则**

- 只记实际踩过的坑；首批使用后补充。
- AI 犯了值得记录的错误时，AGENTS.md 会提示你追加；你确认后在下表加一行。
- **对策必须落到具体位置**：改 AGENTS.md、改 .github/instructions/ 下的某个文件、加 lint 规则、补测试、或更新 architecture-map。写不出具体位置的先不记。
- 第 1.2 节 Pyreverse 核对中发现的问题也记在这里，类别填"Pyreverse"。

| 类别 | 现象 | 原因 | 对策（落到具体位置） |
|---|---|---|---|
| Pyreverse | pyreverse 报 Failed to import module \_\_init\_\_ | 后端多数目录没有 \_\_init\_\_.py，是命名空间包，不能直接传目录 | 传 .py 文件列表并加 --source-roots .，统一用 ruoyi-fastapi-backend/docs/codemap/generate.ps1 |
| Pyreverse | 运行 pyreverse 提示"不是内部或外部命令"；命令还是在 cmd 里执行的 | 未激活装有 pylint 的虚拟环境，或 pylint 未安装；cmd 不识别行尾反引号续行 | 用 PowerShell 并激活虚拟环境，`pyreverse --version` 验证（已写入 §1.2.4） |
| Pyreverse | 临时图输出目录 docs/_generated/ 在 git status 里显示为 ?? 未跟踪 | .gitignore 未加入该目录，或规则写法与 .gitignore 所在层级不匹配 | 按 §1.2.4 的两种写法之一补进 .gitignore，用 git check-ignore -v 验证（backlog T-31） |
| Pyreverse | codemap/README.md 的"Pyreverse 版本"列显示 pyreverse is included in pylint: | 疑似把 pyreverse --version 的第一行当成了版本 | 取输出里的 pylint 版本行（backlog T-32）；脚本是否同样取错需读 generate.ps1 确认 |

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
