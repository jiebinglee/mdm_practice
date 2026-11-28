---
description: 生成或更新 docs/architecture-map.md 第三部分：web/worker 启动与运行环境、业务定时任务、检查与测试命令
agent: agent
---

在 `docs/architecture-map.md` 中生成（或更新）「启动命令与定时任务」。

## 输入

- 文档（位于 `ruoyi-fastapi-backend/docs/`，路径不同时自行定位）：`scheduler_worker.md`、`cli_usage.md`、`local_postgresql.md`。
- 源码：`config/scheduler/`（`worker.py`、`client.py`、`lease.py`）、`config/application_leader.py`、`module_task/`、`app.py`、`server.py`、`common/constant.py`（任务白名单）。
- 命令来源：
  - `.github/workflows/` 下的 `ci-backend.yml`、`ci-e2e.yml`、`ci-frontend.yml`、`ci-quality.yml`；
  - `ruoyi-fastapi-backend/pyproject.toml`；
  - `ruoyi-fastapi-test/` 下的说明文件；
  - `ruoyi-fastapi-frontend/vue3/web/package.json` 与 `ruoyi-fastapi-frontend/vue3/mobile/package.json`。
- 环境：`docker-compose.pg.yml`、`docker.env`、`.env.*`。只写 PostgreSQL 路径，不引用 `.my` 文件或任何 MySQL 内容。
- 仅用于发现冲突、不作为依据：`.github/instructions/backend.instructions.md`（如 §8 的启动命令）。它与文档、代码不一致时，按下文第 5 条标【待确认】。
- 可参考 `ruoyi-fastapi-backend/docs/codemap/dot/scheduler/packages_scheduler.dot` 了解调度模块依赖。

## 内容要求

1. **启动命令与环境**：
   - web 服务与 worker 各自的启动命令，使用 PowerShell 代码块，**每条命令注明工作目录**。
   - 运行前的环境准备：虚拟环境、`.env` 选择、PostgreSQL / Redis 依赖。
2. **职责划分**：web 与 worker 各自负责什么，二者如何通信或协调（leader、lease、client 的作用，以文档和代码为准）。
3. **业务定时任务怎么写**：
   - 在 `module_task/` 中如何编写任务函数，如何注册，如何通过后台管理界面或 SQL 配置调度。
   - 参照 `file_task.py`、`scheduler_test.py` 给出真实示例。
   - **核实：新增业务任务是否必须修改 `JobConstant.JOB_WHITE_LIST`（位于 `common/constant.py`，属底座）。**
     - 若必须修改：标【待确认】，写出这与 `AGENTS.md`「目录与权限」中"底座只调用，不修改"冲突的地方。
     - 若有不改底座的做法：写出具体做法和出处。
   - 如何确认任务已执行（执行日志或相关表）。
   - 明确写出：业务后台任务写在 `module_task/`，不自行另起调度。
4. **检查与测试命令**（在本节下设「### 检查与测试命令」小节）：
   - 后端：ruff、改动模块的 pytest、全量 pytest、岗位浏览器 E2E。
   - 前端：PC 端（`vue3/web`）与移动端（`vue3/mobile`）各自 `package.json` 的脚本；明确写出有无 lint 脚本，没有就写"无"，不要用 `format:check` 冒充 lint。
   - 命令原样引用，每条注明工作目录和来源文件。
5. 只写文档、CI 与代码能确认的内容。
   - 不要启动服务或执行命令来验证；在「检查与测试命令」小节末尾注明"命令来自文档与 CI 配置，未实际运行"。
   - 冲突或不确定处标【待确认】，并同时写出两边的说法和出处。
6. 链接使用相对本文件的相对路径；指向 `AGENTS.md` 时只用章节锚点（如 `../AGENTS.md#命令`），不要用行号。

## 写入规则

- 只改 `## 启动命令与定时任务` 这一节（含本节下的小节），其他部分保持不动，**包括第二部分里的【待确认】**。
- 如果 `docs/architecture-map.md` 不存在，先提示用户运行 `/architecture-map-1-structure`。

## 更新版本头（自动）

内容写完后，在终端运行：

```powershell
git rev-parse --short HEAD
git branch --show-current
Get-Date -Format 'yyyy-MM-dd'
git status --porcelain -- ruoyi-fastapi-backend ruoyi-fastapi-frontend
```

然后只更新文件开头版本表中 **`3 启动命令与定时任务`** 那一行：日期、`<short-sha>`（`<branch>`）、状态填实际值；
有未提交改动时状态写 `最新（含未提交改动）`。不要改其他行，不要编造数值。
若文件开头没有版本表，提示用户先运行 `/architecture-map-1-structure`。

## 完成后

- 列出本节所有【待确认】条目。
- 单独列出「新增业务任务是否需改 `JOB_WHITE_LIST`」的结论，供用户决定是否在 `docs/vibe-coding-backlog.md` 新增决策项。
- 列出第二部分中因本节结果可以去掉的【待确认】（pytest / E2E 精确命令、前端 lint 命令）。只列出，不要修改第二部分。
- 提示用户：
  - 这里整理出的启动命令、检查与测试命令，应同步填入 `AGENTS.md` 的「命令」一节，替换其中的【待补】；
  - 命令未实际运行，请在填入 `AGENTS.md` 之前手动验证一遍 web、worker 的启动命令和 pytest 命令。
