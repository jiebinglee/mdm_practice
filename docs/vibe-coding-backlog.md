### Vibe Coding 待处理任务清单（mdm_practice）

建议路径：docs/vibe-coding-backlog.md（给人看，AI 不需要常读，不必写进 AGENTS.md）
- **用途**：统一管理"方法论落地"过程中尚未完成的事项，避免散落在方法论 §7/§12、playbook §9、architecture-map 的【待确认】和聊天记录里。
- **谁维护**：你。AI 发现新问题时只提议，由你决定是否加入。
- **何时更新**：每处理完一项就改状态；每次复盘（playbook §6）时顺带清一遍；新问题随时追加。
- **状态**：待办 / 进行中 / 已完成 / 待确认
- **优先级**：P0 = 不做就不该开始业务开发；P1 = 开始前最好做完；P2 = 可边做边补
- **编号规则**：D = 待拍板的决策；T = 执行任务。ID 只增不改，完成的任务移到末尾"已完成"。

#### 1. 待拍板的决策（先于业务开发）

| ID | 待决事项 | 选项与建议 | 拍板后要改的文件 | 优先级 | 状态 |
|---|---|---|---|---|---|
| D-02 | **MySQL 清理范围**。除 .my 文件外，源码里还有 MySQL 驱动适配（config/database.py）、生成器元数据适配（module_generator/dao/gen_dao.py）、插件数据库兼容声明（plugins/core/manifest/schema.py）；architecture-map D2 | 建议分两批：①文件、CI、脚本；②代码兼容分支。第②批动底座，必须走 OpenSpec。**已定**：MySQL 残留不提前清理，作为首次使用 OpenSpec 的练手任务（见 T-21）；清理前 AGENTS.md 已写明 AI 不要顺手清理 | OpenSpec 变更 remove-mysql-support 的 proposal 范围；architecture-map D2；方法论 §7 #1 和 §8 的验收标准；backend.instructions.md §3 | P0 | 待办（已定：不单独清理，留到首次 OpenSpec 练手 T-21 时处理；范围仍待定） |
| D-04 | **冻结区范围**：**已定**：plugins/ai 归业务区，vue3/mobile 归工作区，不冻结。**仍待定**：Rust 原生插件、cli/tui、OIDC 身份中心，业务用不用 | 不用的先冻结，稳定后再考虑删除（直接删可能牵连测试和 CI） | AGENTS.md 冻结区【待定】；方法论 §7 #3 | P0 | 待办 |

#### 2. 补全 AGENTS.md 与 architecture-map

| ID | 任务 | 依据与说明 | 涉及文件 | 完成标准 | 优先级 | 状态 |
|---|---|---|---|---|---|---|

#### 3. 文档修整

| ID | 任务 | 依据与说明 | 涉及文件 | 完成标准 | 优先级 | 状态 |
|---|---|---|---|---|---|---|
| T-25 | OpenSpec 启用后，**清理 AGENTS.md 里的过渡条款** | AGENTS.md 里有两处临时说明：①"OpenSpec 尚未启用"（启用前先给书面方案）；②"MySQL 残留暂不处理，留待首次 OpenSpec 清理"。T-21 完成后都应去掉 | AGENTS.md | 两处过渡条款已删除 | P1 | 待办（依赖 T-21） |

#### 4. 开始业务开发前的启动事项

| ID | 任务 | 依据与说明 | 优先级 | 状态 |
|---|---|---|---|---|
| T-19 | 确认 requirements.txt 与 requirements-pg.txt 的关系 | 清理 MySQL 时一并确认（方法论 §7 #7）。地图第三部分显示 requirements-pg.txt 已含项目自身安装项 `.` | P2 | 待办 |
| T-21 | openspec init，用"清理 MySQL"走完第一次完整流程 | 依赖 D-02、T-01（T-01 已完成）；方法论 §8。目前仓库里还没有 openspec/ 目录，尚未启用；MySQL 残留（\*.my 文件、.env.dockermy、sql/ruoyi-fastapi.sql 等）留到这次练手时清理。init 后先看 git diff，确认没有改动 AGENTS.md | P1 | 待办 |
| T-22 | 把练手流程中的摩擦点写入 playbook 第 10 节 | 指令是否生效、tasks 粒度、提交习惯 | P1 | 待办 |
| T-23 | 设计**跨模块依赖检查**的方法 | 单模块的图回答不了；D-01 已完成，按“新增代码不得新增反向依赖”检查，区分地图登记的 6 类既有宿主/装配例外；动态导入及冻结区依赖检查方法仍待设计，结论回写 playbook | P2 | 待办（D-01 前置决策已解除） |
| T-30 | 照地图第 2 分区清单建一个 demo 模块走一遍 | 依赖 D-03（若表结构方式未定，先只走到建表前）；T-28 已完成。走不通的地方就是地图错误，记入 playbook §10。**注意样板 post 的三个问题，别照抄**：①post 没有专用后端测试；②名称和编码的唯一性只在服务层校验，DO 与建表 SQL 没有 UNIQUE 约束；③VO 有 begin_time/end_time，DAO 实际不筛选日期 | P1 | 待办（依赖 D-03） |
| T-34 | 确认**浏览器 E2E 环境缺独立 Worker** 的影响 | 地图第三部分 R5（静态发现，未运行）：根 docker-compose.pg.yml 有独立 Worker，但 ruoyi-fastapi-test/docker-compose.test.pg.yml 只有前端、Web、PostgreSQL、Redis，prepare_e2e_compose.py 也不新增 Worker；而 test_job_management.py 要等调度同步、执行 success 和日志落库。需要实际在专用测试库上跑一次完整 E2E 来确认，不能据此断言 CI 已失败或已通过。结论若是缺口，补 Worker 或调整用例，属改测试环境，先给方案 | P1 | 待办 |

#### 5. 已完成

| ID | 事项 | 验证说明 |
|---|---|---|
| T-05 | 补地图第 1、2 分区**可能遗漏的可复用能力** | 2026-12-01 完成，逐项对照源码。已补入 [architecture-map](architecture-map.md) 第 1 分区：jwt_util、pwd_util、upload_util、file_util、cron_util、string_util、common_util、传输加密（util 与中间件）、前端 `src/plugins`（$modal、$tab、$cache、$download、$auth）及 FileUpload、ImageUpload、ImagePreview、Editor、RightToolbar、ExcelImportDialog、TreePanel、Crontab、JsonEditor；第 2 分区：captcha、notice、online、cache、server、transport_crypto 服务。未写入：message_util 仅 `message_service()` 把短信验证码写日志，是占位实现，需要真实短信时另行设计。仅改文档，未运行测试；地图版本表的提交号未更新（工作区有未提交改动）。 |
| T-29 | 补**后端 pytest 与 E2E 的精确命令**并填入 AGENTS.md | 2026-12-01 完成。保留已有日常 pytest、CLI 测试和 CI 常规集合；在 [AGENTS.md](../AGENTS.md#命令)和[测试 README](../ruoyi-fastapi-test/README.md#windows-原生-e2e无需-docker)补齐精确岗位节点、Windows 原生复跑步骤与报告路径，[架构地图](architecture-map.md#本节待确认事项)同步第二部分和 R3、R4。源码 `2e232dc` 的 Windows 隔离 worktree 实测岗位收集 1 项、harness 58 通过；首次真实岗位运行因加密响应不符合明文断言而失败，沿用现有 E2E 专用传输设置复跑后 1 通过、0 失败、0 跳过，JUnit 门禁通过且无残留岗位测试记录。完整 E2E 和 Worker 任务闭环保留在 T-34。 |
| T-18 | 确认 .env.\* 是否含真实密钥 | 2026-11-30 按本机开发／演示范围完成收尾。原审计与配置隔离已实施：后端四份原配置取消跟踪、保留无密钥模板及 Git／Docker 排除规则，Web／Worker 同源注入、测试配置独立；原相关 pytest 68 项通过。已核对 T-20 修复记录，并再次运行全 CI Python 范围 Ruff lint／format，全部通过（975 个文件格式无需修改）；本次模板隔离 23 项、CI 契约 29 项，共 52 项通过，Git 跟踪／忽略状态符合预期。用户明确公司电脑权限不允许，本项目暂不采用 Docker，真实 Compose／镜像／容器验收不纳入当前范围，未执行且不记为通过；保留既有文件及 CI，不在本任务删除或改造。未读取／修改本机密钥、轮换旧密钥或重写历史，不代表真实部署安全验收或其他 E2E 环境任务完成；详见 [环境配置与密钥安全](../ruoyi-fastapi-backend/docs/environment-secrets.md)。 |
| T-20 | 轻量 Ruff／Prettier／pre-commit 门禁与基线修复 | 2026-11-30 按用户确认的轻量方案完成：pre-commit 4.7.0 复用 Ruff 0.17.1／两端 Prettier 3.9.10，只检查暂存文件；前端语义 lint 明确暂缓，不新增 ESLint。修复原 Ruff lint 25 项／格式 11 文件问题及经追加批准的两处租约实现契约，未降低测试预期或全局关闭规则。全 CI Python 范围 Ruff lint／format、四项 pre-commit、Node 执行器 8 项、CI pytest 83 项、后端相关回归 795 项、两端 format:check／test、PC build:prod 均通过。前几次启动因 Redis 超时失败；用户重启 Redis 后 PING 成功，Web 三个接口 HTTP 200，Worker 初始任务加载成功、健康状态 leader、租约／健康 TTL 均53秒且 owner 一致，两进程保留运行。AI 插件依赖缺失、未启用，不代表插件可用；未跑全后端集合／E2E／远程 CI，未手动提交任务或改连接配置。完整范围与复用能力见 [playbook §5.2](playbook.md#52-轻量提交门禁t-20)。 |
| D-01 | 底座反向依赖规则按建议确定，登记已知宿主/装配依赖例外 | 2026-11-29 用户确认以开源底座上的新增业务开发为重点，现有系统管理能力作为可复用的平台底座，原修改权限不变；核对原 D1 的 6 类源码依赖并在 architecture-map 登记 E-01～E-06，允许保留、不重构历史代码、不授权复制或扩大。AGENTS.md 与 backend.instructions.md 改为“**新增代码**不得新增反向依赖”（包括修改已有文件时新增的依赖），playbook §1.2.3／§9 同步，T-23 前置决策已解除但检查方法仍待办。相对链接目标、行号范围、代码围栏、指令元数据、6 类例外数量、编辑器诊断及 git diff --check 均通过；仅改文档与指令，不改源码或图产物，未运行后端 Ruff／pytest、前端 format:check／test／build:prod 或 E2E，不代表全库单向依赖或自动门禁已通过。 |
| T-13 | 后端编码规范与 AGENTS.md 对齐 | 2026-11-29 核对 AGENTS、架构地图、pyproject、Ruff 和现有源码入口后修正六处：仅 PostgreSQL（不清理历史残留）、新业务 module_<业务名>、真实岗位样板、最低 Python 3.10、D-03 未定前不新增迁移文件、CLI Web／独立 Worker 启动；另补类型、UTC、事务、并发唯一性和协议端点边界。相对链接、元数据、围栏与差异空白检查通过；仅改文档，未运行后端 Ruff／pytest、前端检查／构建或 E2E。不代表 D-01／D-02／D-03 已拍板。 |
| T-24 | 补齐编码规范并确定移动端独立规范 | 2026-11-29 更新 PC 规范并收窄到 web 包，补 mobile、testing、sql、scripts，与 backend 共 6 份；移动端沿用 uni-app 自身组件、生命周期、请求和 Pinia，不套 PC Element Plus／动态路由规则。AGENTS 按需索引与方法论数量／清单已同步。六份元数据、围栏、相对链接与新旧文件空白检查通过；仅文档验证，未运行业务测试／构建，未在新会话验证自动附加。工具门禁 T-20、迁移决策 D-03、E2E 命令 T-29 和环境 T-34 仍独立待办。 |
| T-35 | 精简地图第三部分并约束 runtime 提示词 | 2026-11-29 在现有初步精简上继续压缩：配置字段改为源码引用与接入注意事项，日常检查统一引用 AGENTS.md，删除包脚本展开与重复的本机命令，保留 CI 差异、E2E 安全前提和来源。第三部分从本次 HEAD 的 294 行减至 191 行，字符量减少约 16.6%；前两部分、版本表与 R1–R5 逐字比较不变，无本机绝对路径、平台脚本整表或种子 INSERT。runtime 提示词已要求相对工作目录、只列必要检查／测试／构建调用、不重复 AGENTS 日常命令，并保留已有验证记录。相对链接目标、代码围栏、编辑器诊断与 git diff --check 均通过；仅改文档和提示词，未运行后端 ruff／pytest、前端 format:check／test／build:prod 或浏览器 E2E。未运行涉及其他任务的 apply_docs_edits.py，未改源码或图产物。 |
| T-31 | 把临时图目录加入 .gitignore 并确认生效 | 2026-11-29 在本机核验：根 .gitignore 第 157 行已含 `ruoyi-fastapi-backend/docs/_generated/`，无需重复修改。现有临时图 classes_post.dot、packages_post.dot 均由 `git check-ignore -v` 命中该规则；`git ls-files -- ruoyi-fastapi-backend/docs/_generated/` 无输出，确认没有已跟踪文件；`git status --porcelain --untracked-files=all -- ruoyi-fastapi-backend/docs/_generated/` 无输出，临时图未出现在普通 Git 状态中。仅更新任务记录，未重新生成或修改图文件。 |
| T-01 | Web / Worker 启动命令填入 AGENTS.md | AGENTS.md「命令」已写 `ruoyi app run --env=dev` 与 `ruoyi job worker --env=dev`，并注明 Web 不执行定时任务。architecture-map 第三部分已生成（版本表第 3 行：2026-11-29，5b7fa1f）。用户在本机验证：Web、Worker 分别启动成功；后台"执行一次"种子任务"系统默认（无参）"，Worker 日志显示执行成功（我看到用户贴出的日志，未自行运行）。我未在仓库内核验 AGENTS.md 新版，覆盖入库后生效。备注：backend.instructions.md §8 的旧口径见 T-13 ⑥ |
| T-02 | 前端检查命令填入 AGENTS.md | PC 端：format:check、test、build:prod；移动端：format:check、test；两端均无 lint 脚本（是否新增见 T-20）。用户在本机实际运行通过。本机 pnpm / node 不在系统 PATH，每个新 PowerShell 需先设置一次 PATH；具体命令放在 playbook §5.1（含本机工具目录，换机器要改），AGENTS.md「命令」只留指引我未在仓库内核验 AGENTS.md 新版；同时把「完成标准」里的"前端 lint"改成了实际存在的检查名称 |
| — | 确认新增业务定时任务无需修改 JOB_WHITE_LIST | 用户 grep 得到 ruoyi-fastapi-backend/common/constant.py:132：`JOB_WHITE_LIST = ['module_task']`。我读了 config/scheduler/job_adapter.py：validate_allowed_target() 按"前缀加点"匹配，即调用目标须以 `module_task.` 开头。因此业务任务写在 module_task/ 下即可，无需改底座，与 AGENTS.md 不冲突；已在 AGENTS.md「目录与权限」业务定时任务一行补充 |
| — | 方法论 §10 的 AGENTS.md 草稿已删除，改为"以仓库根 AGENTS.md 为准" | 已核对方法论当前内容 |
| — | AGENTS.md 中 codemap 路径部分修正 | "开始任何任务前"和"保持文档同步"两处已写成完整路径；其余见 T-08 |
| — | playbook 新增统一踩坑入口 | 已出稿，见 T-11 |
| T-04 | 提交当前改动后重新记录提交号 | 已提交；用 git diff --stat 259220e HEAD -- ruoyi-fastapi-backend ruoyi-fastapi-frontend 核对（HEAD 为 0ef1efc），24 个文件全是新增（docs/codemap/ 下的文件和两个根目录测试 .dot），无源码改动，地图与 README 内容仍然准确，无需重新生成；两个根目录测试 .dot 已删除并提交，git status 干净；地图版本表和 codemap/README.md 的提交号、状态已由用户手动更新，git grep -n "259220e" -- docs ruoyi-fastapi-backend/docs 无输出（用户提供的截图），旧提交号已无残留。我未在仓库内核验更新后的具体内容 |
| T-08 | AGENTS.md 路径简写统一 | 对照 tree.txt 核对，已改为 ruoyi-fastapi-backend/、ruoyi-fastapi-frontend/ 等完整路径；新版 AGENTS.md 覆盖入库后生效 |
| T-09 | codemap 禁止编辑的范围写清 | 已定：只有 dot/ 是生成产物（svg/、mmd/ 不用）；AGENTS.md 已改为只写 dot/，并注明 README 生成信息需人工更新 |
| T-06 | codemap 的 svg/、mmd/ 不再使用，README 与生成脚本已同步 | README 已删除 svg/mmd 相关内容；generate.ps1 经用户确认已只生成 dot/（我未在仓库内读取该脚本）；git grep 在 ruoyi-fastapi-backend/docs、AGENTS.md、.github 下无 svg/mmd/graphviz 残留（命中的 --format 为无关误报）；后端根目录里出现过的两个测试 .dot 文件已删除（见 T-04）。用户已实际运行 generate.ps1 -Module admin，git status 干净，确认只生成 dot/（我未在仓库内核验）。"对 docs/ 根目录再跑一次 git grep"一项用户确认不影响大局，不再追查，按完成处理 |
| T-14 | 确认 instructions 文件的建立情况 | 以更新后的 tree.txt 为准：.github/instructions/ 下有 backend、frontend 两个，没有测试、SQL。后续见 T-24 |
| T-26 | AGENTS.md 与 architecture-map 的分区口径同步 | 以 architecture-map 为准，已定：①module_generator/、module_plugin/ 从业务区移到系统管理（小改可以，大改走 OpenSpec）；②exceptions/、sub_applications/ 保持底座；③plugins/ai 保持业务区、vue3/mobile 保持工作区（D-04 已定，地图第 1 分区无对应内容，补入见 T-05）；④app.py、server.py 加入底座（对应地图第 8 分区"应用装配"）；⑤architecture-map 无权限分区，无需改动。仅改 AGENTS.md「目录与权限」表的三处；新版覆盖入库后生效 |
| T-16 | 删除 playbook-pyreverse-section.md | 用户确认文件已删除（我未在仓库内核验）；内容已并入 playbook §1.2。playbook 变更记录里保留的合并说明是历史记录，不需要改 |
| T-10 | AGENTS.md 里的踩坑引用指向第 10 节 | 已改为"docs/playbook.md 第 10 节踩坑记录"；覆盖入库后生效 |
| T-17 | AGENTS.md 里 docs/conventions.md 的引用 | 已改指向 .github/instructions/，无"【待建】"；覆盖入库后生效 |
| D-05 | 不建 copilot-instructions.md | 已拍板：和 AGENTS.md 同属常驻规则，避免两份规则；编码规范统一放在 .github/instructions/。后续改动见 T-12、T-15 ③ |
| D-06 | 不建 docs/conventions.md | 已拍板：规范细则放在 .github/instructions/，AGENTS.md 改指向该目录；需要"给人看的汇总版"时再建。后续改动见 T-17、T-24、T-27 |
| T-11 | 用新版 playbook.md 覆盖入库 | 新版含第 10 节、无 1.2.6；覆盖入库后生效 |
| T-12 | playbook 里 copilot-instructions.md 的引用按 D-05 修改 | §0、§2.1、§6、§8、§9 已按 D-05 修改；覆盖入库后生效 |
| T-27 | playbook 里 docs/conventions.md 的引用按 D-06 修改 | §2 开头、§2.2、§8、§9、§10 已改；覆盖入库后生效 |
| T-15 | 方法论文档收尾 | ①§9 已只保留"见 .github/prompts/"；②§12 已勾选"创建 AGENTS.md""创建 docs/playbook.md"，"第 10 节"指向已去掉（原合并项已拆成"创建 AGENTS.md"和"拆出 4 个 instructions 文件"两条，后者未勾选，见 T-24）；③§5 已改为"不建 copilot-instructions.md，编码规范放 .github/instructions/"，与 D-05 一致；另按 T-06 把 §2、§6 里的 dot/svg/mmd 改为仅 dot。新版方法论覆盖入库后生效 |
| T-07 | architecture-map 里指向 AGENTS.md 的行号锚点改成章节名 | 3 处已改（均已在 AGENTS.md 当前版本核对章节存在）：①第一部分导语 #L28-L56 → 「目录与权限」；②D1 #L37-L41 → 「目录与权限」（"底座不得反向依赖业务模块"在该节末尾）；③D2 #L10 → 「项目概述」（"仅 PostgreSQL"）。链接写法为 ../AGENTS.md#章节名，改 AGENTS.md 行号不再失效；若日后重命名这两个标题需同步改。architecture-map 里 AGENTS.md 的行号锚点已无残留；指向其他文件的行号锚点（codemap/README.md、pyproject.toml、源码）未动，不在本任务范围。新版 architecture-map 覆盖入库后生效 |
| D-07 | 样板模块用 post | 已拍板统一用 post（更简单）。地图第 2 分区目录职责里的分层样板已由 user_\* 改为 post_controller.py、post_service.py、post_dao.py；"可复用能力"表里 UserService 的 user_service.py 链接是登录与权限数据的复用入口，不是样板，保留不改；提示词 2 已用 post 并更新入库。用户确认已完成并提交（我未在仓库内核验）。后续见 T-03 |
| T-03 | 运行第 2 个提示词，生成地图第二部分"新增一个标准业务模块的步骤清单" | 地图第二部分已生成：15 步清单加 8 条"容易漏的地方"；版本表第 2 行为 2026-11-29、c737142（chore/cleanup-remove-react-vue2-keep-vue3）、最新。据用户上传的 architecture-map.md 检查：菜单 SQL 只引用 ruoyi-fastapi-pg.sql，无 MySQL 引用；表结构一步按 D-03 标【待确认】，未新增迁移文件；另有【待确认】两处（pytest/E2E 精确命令见 T-29，前端 lint 命令见 T-02/T-20）。**未在仓库内核验**路径是否存在，也未核对 git diff 是否只改了该节和版本表第 2 行；§1.2.3 第 4 项核对及行号锚点修正见 T-28。后续见 T-28、T-29、T-30 |
| T-28 | 核对地图第 2 分区的路径，并修正行号锚点 | ①Python 的 5 个 post 文件用临时图核对（playbook §1.2.4）：用户已验证通过；②SQL、前端、测试等非 Python 路径用 git ls-files / Test-Path 逐个核对：用户已验证通过（①②均为用户在仓库内执行，我未核验）；③最后一步里的 AGENTS.md#L18-L22 已改为 [AGENTS.md「命令」](../AGENTS.md#命令)：该步引用的 ruff 检查、pytest、前端检查命令都在 AGENTS.md「命令」节，与 T-07 同样改用章节名，不再依赖行号；据上传的 architecture-map，AGENTS.md 的链接均不带行号锚点（我只检查了上传的地图，未在仓库内核验；日后重命名「命令」标题需同步改）；④版本表第 1 行状态已完成：用户在仓库执行 git 命令得到 HEAD 为 c737142；git diff --stat 2c101d9 c737142 显示后端、前端目录只改了 codemap/README.md 一个文件（内容是提交号 259220e 换成 2c101d9，无源码改动），所以第 1 部分仍有效，无需重跑提示词 1，地图第 15 行的 2c101d9 与 README 一致；⑤用户未反馈需写入 playbook §10 的核对发现，不新增条目。docs/\_generated/ 是否已清理见 T-31。新版 architecture-map 覆盖入库后生效 |
| T-33 | 修正 cli_usage.md 里过期的 pytest 单文件示例 | 我通过 GitHub 连接器读取了默认分支上的 ruoyi-fastapi-backend/docs/cli_usage.md：全文只有 §5.9 一处单文件示例，已写成 `ruoyi dev test tests/utils/test_log_sanitize_util.py`；列出 ruoyi-fastapi-backend/tests/utils/ 目录，test_log_sanitize_util.py 确实在其中，路径与实际文件一致。用户此前在本机验证过 `ruoyi dev test <路径> -q` 可用。**未核验**：①是哪次提交把该修正带入默认分支（未查 git log）；②architecture-map 第三部分 R3 里对该问题的描述是否已同步（未读取该文件，见 T-35 的补丁脚本）；③我没有在本机运行该示例命令 |
| T-32 | 修正 codemap/README.md 的"Pyreverse 版本"列 | 已运行 `.venv\Scripts\pyreverse.exe --version`，确认第二行是 `pylint 4.1.4`；修正 generate.ps1，改为筛选以 `pylint ` 开头的行；README 的 10 行 Pyreverse 版本均已更新为 `pylint 4.1.4`。本任务只涉及文档与生成脚本，未修改 codemap dot 产物或业务代码。 |
| D-03 | 业务表结构变更统一采用手写 PostgreSQL 增量 SQL 脚本 + sys_schema_migration 台账，冻结 alembic（P0，已完成） | 2026-11-29 已完成。依据：①上游从未生成过迁移（无 versions/），其自身实践为全量 SQL + create_all；②仓库插件侧已有同构且成熟的 SQL 迁移约定（plugins/*/migrations/postgresql/00N_*.sql + sys_plugin_migration 台账）；③alembic 保留不删，因底座 cli/ 的 db 命令与其强耦合，删除属底座大改且运行时收益为零；该保留与是否跟随上游无关。新增 sql/migrations/README.md 与 001 台账脚本，已落地命名、顺序、事务及自身登记规则；初始化脚本同步台账表，AGENTS.md 指定条款、architecture-map 第二部分与 R2、methodology §7 #2 口径已改，alembic/README 已加冻结标注；未运行 alembic，未改动 cli/。sql/ruoyi-fastapi-pg.sql 仅作新库初始化基线，禁止当升级脚本重跑，create_all 不负责补列。初始化 SQL 仅新增一条与首个脚本一致的 CREATE TABLE；未新增 ORM、执行器或依赖，未执行数据库迁移，不代表真实库升级／回滚验证已完成。后续 T-36 已由用户确定为 ruoyi db 系列命令与 alembic 一并冻结，保留在底座中，不再使用，不实施 CLI 改造。 |
| T-36 | ruoyi db 系列命令与 alembic 一并冻结，保留在底座中，不再使用（P1，已完成） | 2026-11-29 用户确认冻结整个 ruoyi db 命令组，包括 check、current、heads、history 等诊断命令；不增加 SQL 迁移子命令，不改造 CLI 接入 SQL 台账，也不删除现有 CLI／alembic 文件或依赖。原“新增 SQL 子命令或仅用于诊断”的二选一评估已被本决定替代，原约 945 行 CLI／5 个测试文件的改造范围不实施。AGENTS.md、architecture-map、methodology、sql/migrations/README.md 与 alembic/README 已同步；仅更新规则与文档，未改动底座源码、SQL 或测试，未运行 ruoyi db、alembic 或数据库迁移。表结构变更继续仅使用 SQL 增量脚本 + sys_schema_migration 台账，由获授权的数据库维护人员执行与核验；此完成状态仅指冻结决策与文档落地，不代表运行时代码被禁用或真实库迁移已验证。 |
