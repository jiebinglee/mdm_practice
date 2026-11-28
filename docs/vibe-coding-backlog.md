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
| D-01 | **底座反向依赖业务**的规则口径。architecture-map D1 已确认现有代码里有 6 处这类依赖（认证依赖→管理登录服务、身份中心→管理用户模型、调度→管理 DAO、工具→生成器 VO、插件宿主→管理服务、CLI 网关→生成器服务） | 建议：把这 6 处登记为"已知宿主/装配依赖例外"，规则改为"**新增代码**不得新增反向依赖"。另一选项是逐个重划边界，成本高，不建议 | AGENTS.md 的"底座不得反向依赖业务模块"一行；architecture-map D1；playbook §1.2.3 的"待另行讨论"和 §9 末项 | P0 | 待办 |
| D-02 | **MySQL 清理范围**。除 .my 文件外，源码里还有 MySQL 驱动适配（config/database.py）、生成器元数据适配（module_generator/dao/gen_dao.py）、插件数据库兼容声明（plugins/core/manifest/schema.py）；architecture-map D2 | 建议分两批：①文件、CI、脚本；②代码兼容分支。第②批动底座，必须走 OpenSpec。**已定**：MySQL 残留不提前清理，作为首次使用 OpenSpec 的练手任务（见 T-21）；清理前 AGENTS.md 已写明 AI 不要顺手清理 | OpenSpec 变更 remove-mysql-support 的 proposal 范围；architecture-map D2；方法论 §7 #1 和 §8 的验收标准；backend.instructions.md §3 | P0 | 待办（已定：不单独清理，留到首次 OpenSpec 练手 T-21 时处理；范围仍待定） |
| D-03 | **表结构变更方式**：alembic 还是 SQL 脚本（alembic 目录下目前没有 versions/） | 方法论倾向 alembic，前提是先建基线迁移；**你的倾向**：SQL 脚本更直接，alembic 还没研究、担心太复杂。目前只看到 alembic 目录下有 env.py、README、script.py.mako，没有 versions/。选定前 AGENTS.md 禁止新增迁移文件。**补充（来自地图第 2 分区）**：sql/ruoyi-fastapi-pg.sql 是含 drop table 的完整初始化脚本，不能当升级脚本重跑；Web 启动时靠 Base.metadata.create_all 建表。若选 SQL 脚本，还需另定增量脚本的约定（放哪、怎么命名、怎么执行） | AGENTS.md 两处【待定】；backend.instructions.md §3 最后一条（目前要求同步提供建表/改表 SQL）；方法论 §7 #2 | P0 | 待办 |
| D-04 | **冻结区范围**：**已定**：plugins/ai 归业务区，vue3/mobile 归工作区，不冻结。**仍待定**：Rust 原生插件、cli/tui、OIDC 身份中心，业务用不用 | 不用的先冻结，稳定后再考虑删除（直接删可能牵连测试和 CI） | AGENTS.md 冻结区【待定】；方法论 §7 #3 | P0 | 待办 |

#### 2. 补全 AGENTS.md 与 architecture-map

| ID | 任务 | 依据与说明 | 涉及文件 | 完成标准 | 优先级 | 状态 |
|---|---|---|---|---|---|---|
| T-01 | 提取 **Web / Worker 启动命令**并填入 AGENTS.md | 运行第 3 个提示词（.github/prompts/ 下的 runtime 提示词）；backend.instructions.md §8 里有 python app.py --env=dev，可作为候选，需用 docs/scheduler_worker.md 核实 | AGENTS.md；architecture-map 第三部分 | AGENTS.md 无"启动：【待补】"；地图第三部分版本头有日期和提交 | P0 | 待办 |
| T-02 | 补**前端检查命令** | 以 ruoyi-fastapi-frontend/vue3/web 和 vue3/mobile 各自 package.json 的 scripts 为准（移动端已算工作区）。**补充（据地图第 2 分区，未核验）**：vue3/web/package.json 有 format:check、test、build:prod，无 lint 脚本；AGENTS.md 先填这三项，是否新增 lint 归入 T-20 | AGENTS.md | AGENTS.md 无"前端检查：【待补】" | P0 | 待办 |
| T-05 | 补地图第 1、2 分区**可能遗漏的可复用能力** | 对照目录树的推断，需对照源码确认：后端 utils 里的 jwt_util、pwd_util、upload_util、file_util、cron_util、string_util、common_util、message_util；前端 src/plugins（modal、download、tab、cache）与 FileUpload、ImageUpload、Editor、ExcelImportDialog、TreePanel、Crontab、RightToolbar 等组件；管理服务 captcha、notice、online、cache、server、transport_crypto | architecture-map 第 1、2 分区 | 确认存在的已补入；不存在的不写 | P1 | 待办 |
| T-29 | 补**后端 pytest 与 E2E 的精确命令**并填入 AGENTS.md | 地图第 2 分区最后一步的【待确认】：AGENTS.md 只写了测试范围，ruoyi-fastapi-backend/pyproject.toml 里没有测试命令入口。需从 CI（.github/workflows/）和 ruoyi-fastapi-test 的说明核实，不要自编 | AGENTS.md；architecture-map 第二部分（去掉对应【待确认】） | AGENTS.md 有改动模块 pytest、全量 pytest、岗位 E2E 的命令；地图对应【待确认】已去掉 | P0 | 待办 |

#### 3. 文档修整

| ID | 任务 | 依据与说明 | 涉及文件 | 完成标准 | 优先级 | 状态 |
|---|---|---|---|---|---|---|
| T-13 | backend.instructions.md 与 AGENTS.md **对齐** | ①§3 写"同时兼容 MySQL 与 PostgreSQL"，AGENTS.md 是"仅 PostgreSQL、不恢复 MySQL"（D-02）；②§1 写"新模块放在 module_admin/ 下"，AGENTS.md 是业务区 module\_\<业务名\>/，module_admin 大改要走 OpenSpec；③§2 模板写 system_user_controller.py，地图里的样板是 user_controller.py，需确认文件是否存在；④§4 写"兼容 Python 3.9"，需对照 pyproject.toml 确认；⑤§3 要求"同步提供建表/改表 SQL"，与 D-03 相关 | .github/instructions/backend.instructions.md | 五处都与 AGENTS.md 和实际代码一致 | P0 | 待办 |
| T-24 | **补齐缺少的编码规范**（.github/instructions/） | D-05、D-06 已定：编码规范统一放在该目录。backend、frontend 两个文件已就位（目录树已确认），**现阶段不核对内容正确性**。尚缺：测试、SQL 规范（方法论原规划四个）；移动端（uni-app）是否沿用 frontend 的规范，需一并确认。补建，或在方法论里把数量改成实际数量。后端内容与 AGENTS.md 的对齐见 T-13 | .github/instructions/；vibe-coding-methodology.md | 缺少的规范已补建，或方法论里的数量已调整；移动端有结论 | P1 | 待办 |
| T-25 | OpenSpec 启用后，**清理 AGENTS.md 里的过渡条款** | AGENTS.md 里有两处临时说明：①"OpenSpec 尚未启用"（启用前先给书面方案）；②"MySQL 残留暂不处理，留待首次 OpenSpec 清理"。T-21 完成后都应去掉 | AGENTS.md | 两处过渡条款已删除 | P1 | 待办（依赖 T-21） |
| T-31 | 把 docs/\_generated/ 加入 .gitignore 并确认生效 | playbook §1.2.4 要求临时图不入库，但用户运行 pyreverse 后 git status --porcelain 显示 ?? ruoyi-fastapi-backend/docs/\_generated/，说明当前没被忽略。可能原因：根目录 .gitignore 里写 docs/\_generated/ 只匹配根下的 docs，匹配不到 ruoyi-fastapi-backend/docs。做法：根 .gitignore 写 ruoyi-fastapi-backend/docs/\_generated/，或后端目录的 .gitignore 写 docs/\_generated/；用 git check-ignore -v 验证。我未读取仓库的 .gitignore，原因是推测 | .gitignore | 生成临时图后 git status --porcelain 无该目录；git check-ignore -v 能命中 | P1 | 待办 |
| T-32 | 修正 codemap/README.md 的"Pyreverse 版本"列 | 用户贴出的 git diff 里，表格 10 行该列都是 pyreverse is included in pylint:，不是版本号，像是 pyreverse --version 的第一行被截取；generate.ps1 打印表格行时可能是同一个取值逻辑（我未读取脚本）。先运行 pyreverse --version 确认哪一行是版本号 | ruoyi-fastapi-backend/docs/codemap/README.md；generate.ps1 | 该列写实际的 pylint 版本；脚本取对行，重新运行不再出现该文字 | P2 | 待办 |

#### 4. 开始业务开发前的启动事项

| ID | 任务 | 依据与说明 | 优先级 | 状态 |
|---|---|---|---|---|
| T-18 | 确认 .env.\* 是否含真实密钥 | git ls-files 查是否被跟踪；含密钥的改成 .env.example（方法论 §7 #4） | P0 | 待办 |
| T-19 | 确认 requirements.txt 与 requirements-pg.txt 的关系 | 清理 MySQL 时一并确认（方法论 §7 #7） | P2 | 待办 |
| T-20 | 配好 ruff / 前端 lint / pre-commit，确认现有代码能通过 | 方法论 §12；AGENTS.md 要求任务结束前必须跑检查 | P1 | 待办 |
| T-21 | openspec init，用"清理 MySQL"走完第一次完整流程 | 依赖 D-02、T-01；方法论 §8。目前仓库里还没有 openspec/ 目录，尚未启用；MySQL 残留（\*.my 文件、.env.dockermy、sql/ruoyi-fastapi.sql 等）留到这次练手时清理 | P1 | 待办 |
| T-22 | 把练手流程中的摩擦点写入 playbook 第 10 节 | 指令是否生效、tasks 粒度、提交习惯 | P1 | 待办 |
| T-23 | 设计**跨模块依赖检查**的方法 | 单模块的图回答不了；D-01 拍板后再做，结论回写 playbook | P2 | 待办（依赖 D-01） |
| T-30 | 照地图第 2 分区清单建一个 demo 模块走一遍 | 依赖 D-03（若表结构方式未定，先只走到建表前）；T-28 已完成。走不通的地方就是地图错误，记入 playbook §10。**注意样板 post 的三个问题，别照抄**：①post 没有专用后端测试；②名称和编码的唯一性只在服务层校验，DO 与建表 SQL 没有 UNIQUE 约束；③VO 有 begin_time/end_time，DAO 实际不筛选日期 | P1 | 待办（依赖 D-03） |

#### 5. 已完成

| ID | 事项 | 验证说明 |
|---|---|---|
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

#### 6. 使用方式

- 开新对话继续方法论工作时，先让 AI 读本文件，再说要处理哪个 ID。
- 一个任务做完：改状态、移到"已完成"、在涉及的文档里同步，必要时在 playbook 变更记录加一行。
- 决策类（D）拍板后，务必回写"拍板后要改的文件"里列出的位置，并把对应的【待定】【待确认】标记去掉。
