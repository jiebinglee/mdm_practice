## Backend Codemap

本目录保存 RuoYi-FastAPI 后端 Python 代码的静态 codemap，供团队了解模块结构、类关系和包依赖，也可作为 Vibe Coding 的上下文输入。
本目录是 Pyreverse **机械生成**的结构图。仓库根目录 docs/architecture-map.md 是 Copilot 生成、人工审阅的代码地图（目录职责、可复用能力、新增模块清单），是 AI 的日常入口；本目录用于核对它并补充查询，核对方法见 docs/playbook.md。

### 产物目录

```
codemap\
├─ README.md
├─ generate.ps1          # 生成脚本（只生成 dot）
└─ dot\
   ├─ infrastructure\
   ├─ scheduler\
   ├─ admin\
   ├─ identity\
   ├─ generator\
   ├─ plugin\
   ├─ plugin-core\
   ├─ task\
   ├─ cli\
   └─ application\
```

- generate.ps1：生成脚本，按模块生成 dot。
- dot/：Pyreverse 生成的 DOT 原始产物，适合 AI、脚本和 Graphviz 后续处理。
- classes_*.dot：类、继承、成员和类关联。
- packages_*.dot：包和模块依赖。

### 生成信息

建议按模块记录，便于只更新部分 codemap：

| 模块 | 源码分支 | 源码提交 | 生成日期 | Pyreverse 版本 | 状态 |
|---|---|---|---|---|---|
| infrastructure | chore/cleanup-remove-react-vue2-keep-vue3 | 259220e | 2026-11-19 | pyreverse is included in pylint: | 最新 |
| scheduler | chore/cleanup-remove-react-vue2-keep-vue3 | 259220e | 2026-11-19 | pyreverse is included in pylint: | 最新 |
| admin | chore/cleanup-remove-react-vue2-keep-vue3 | 259220e | 2026-11-19 | pyreverse is included in pylint: | 最新 |
| identity | chore/cleanup-remove-react-vue2-keep-vue3 | 259220e | 2026-11-19 | pyreverse is included in pylint: | 最新 |
| generator | chore/cleanup-remove-react-vue2-keep-vue3 | 259220e | 2026-11-19 | pyreverse is included in pylint: | 最新 |
| plugin | chore/cleanup-remove-react-vue2-keep-vue3 | 259220e | 2026-11-19 | pyreverse is included in pylint: | 最新 |
| plugin-core | chore/cleanup-remove-react-vue2-keep-vue3 | 259220e | 2026-11-19 | pyreverse is included in pylint: | 最新 |
| task | chore/cleanup-remove-react-vue2-keep-vue3 | 259220e | 2026-11-19 | pyreverse is included in pylint: | 最新 |
| cli | chore/cleanup-remove-react-vue2-keep-vue3 | 259220e | 2026-11-19 | pyreverse is included in pylint: | 最新 |
| application | chore/cleanup-remove-react-vue2-keep-vue3 | 259220e | 2026-11-19 | pyreverse is included in pylint: | 最新 |

generate.ps1 运行结束时会打印可直接粘贴的表格行；下面的命令用于手动获取：

```powershell
git branch --show-current
git rev-parse --short HEAD
Get-Date -Format 'yyyy-MM-dd'
pyreverse --version
```

输出含义：
- git branch --show-current：当前分支，例如 agents/pylint-pyreverse-guide。
- git rev-parse --short HEAD：当前源码提交的短 SHA，例如 259220e。
- Get-Date -Format 'yyyy-MM-dd'：生成日期，例如 2026-11-19。
- pyreverse --version：当前 Pyreverse/Pylint 版本，例如 pylint 4.x.x。

更新规则：
- 全部模块重新生成：覆盖各模块的分支、提交、日期和版本。
- 只重新生成一个模块：只更新该模块对应行，不覆盖其他模块记录。
- 代码结构已经改变但产物尚未更新：将对应模块状态标记为 待更新。
- 已完整重新生成所有模块：各模块可以统一更新为同一个源码提交。

### 生成

#### 为什么不直接传目录

后端大部分目录（module_admin、module_identity、common、config、utils 等）没有 \_\_init\_\_.py，是隐式命名空间包。直接把目录传给 pyreverse 会报 Failed to import module \_\_init\_\_。因此统一改为“显式传入 .py 文件列表 + --source-roots .”，由 generate.ps1 完成。
该方式已在 admin 模块验证：包名带完整层级，包图有依赖边，类图有真实的类。

#### 模块与源码路径

| 模块 | 源码路径 | 排除 | 说明 |
|---|---|---|---|
| infrastructure | common utils exceptions middlewares config | config\scheduler | 公共基础设施 |
| scheduler | config\scheduler |  | 调度器（web / worker 拆分的核心） |
| admin | module_admin |  | 系统管理（样板模块） |
| identity | module_identity |  | 身份中心（OAuth / OIDC） |
| generator | module_generator | module_generator\templates | 代码生成器 |
| plugin | module_plugin |  | 插件管理接口 |
| plugin-core | plugins\core |  | 插件运行时核心 |
| task | module_task |  | 业务定时任务 |
| cli | cli |  | 命令行工具 |
| application | app.py server.py sub_applications |  | 应用入口与子应用 |

不在范围内：plugins\ai、plugins\examples、tests、scripts、sql、alembic、assets。

#### 用法

在任意目录执行，脚本会自行定位后端根目录：

```powershell
.\docs\codemap\generate.ps1                              # 全部模块
.\docs\codemap\generate.ps1 -Module admin,task           # 指定模块
.\docs\codemap\generate.ps1 -Module admin -PyreverseArgs '-k'   # 只显示类名，图太大时使用
```

- 新增或调整模块：修改脚本顶部的 $modules 表，同时更新上面的表和“生成信息”表。
- 某个模块文件过多、超出 Windows 命令行长度限制时，脚本会报错；此时在 $modules 表中把它拆成多个条目（如 cli-groups、cli-tui）。
- 首次使用建议先 -Module admin 试跑，确认无误再全量生成。

#### 手动生成单个模块

```powershell
# 在 ruoyi-fastapi-backend 目录执行
pyreverse -o dot -d .\docs\codemap\dot\admin -p admin --source-roots . `
  (Get-ChildItem module_admin -Recurse -Filter *.py | Resolve-Path -Relative)
```

先用 pyreverse --help 确认当前版本支持 --source-roots。

### 检查产物是否过期

生成信息表记录了每个模块的源码提交，可用它判断某模块的图是否落后于代码。在 ruoyi-fastapi-backend 目录执行，\<sha\> 取自上表对应模块的“源码提交”：

```powershell
$sha = '<sha>'
# 1) 有无文件新增、删除、重命名（通常意味着结构变化，需要重新生成）
git diff --name-status --diff-filter=ADR $sha..HEAD -- module_admin
# 2) 改动概览（仅作提示，需人工判断是否影响类或模块关系）
git diff --stat $sha..HEAD -- module_admin
```

把 module_admin 换成上方“模块与源码路径”表中对应模块的路径，多个路径依次写在 -- 之后。注意 git 路径用 / 分隔，例如 config/scheduler；检查 infrastructure 时需排除 scheduler：-- common utils exceptions middlewares config ':(exclude)config/scheduler'。

判断方式：
- 第 1 条有输出：按“必须重新生成”处理，或将状态标为 待更新。
- 只有第 2 条有输出：看改动是否涉及类、继承、依赖，不涉及则无需重新生成。
- 生成信息表中还是占位值，或提交已不在当前历史中（如 rebase 后）：直接重新生成。

### 注意事项
- Pyreverse 是静态分析工具，不执行项目代码。
- 大部分目录没有 \_\_init\_\_.py，必须用 generate.ps1（或上面的手动写法）生成，不能直接传目录。
- 不需要先运行 Pylint，也不需要 Pylint 通过检查。
- Pyreverse 不能完整展示 FastAPI 动态路由、依赖注入、事件和插件运行时注册。
- 先生成模块级小图，需要整体概览时再合并。
- 生成结果属于对应的源码分支和提交，应避免将过期图误认为最新架构。
- 本目录是需要与团队共享的受版本控制产物，不应加入 .gitignore。
- 给 AI 使用时按需读取（优先 packages_*，再读相关的 classes_*），不要一次读入全部文件。
