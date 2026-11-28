---
description: 生成或更新 docs/architecture-map.md 第三部分：web/worker 启动命令与业务定时任务
agent: agent
---

在 `docs/architecture-map.md` 中生成（或更新）「启动命令与定时任务」。

## 输入

- `scheduler_worker.md` 和 `cli_usage.md`（位于 `ruoyi-fastapi-backend/docs/` 下；路径不同时自行定位）。
- 源码：`config/scheduler/`（`worker.py`、`client.py`、`lease.py`）、`config/application_leader.py`、`module_task/`、`app.py`、`server.py`。
- 可参考 `ruoyi-fastapi-backend/docs/codemap/dot/scheduler/packages_scheduler.dot` 了解调度模块依赖。

## 内容要求

1. **启动命令**：web 服务与 worker 各自的启动命令（含 Windows PowerShell 写法），以及运行前需要的环境准备（虚拟环境、`.env` 选择、PostgreSQL / Redis 依赖）。
2. **职责划分**：web 与 worker 各自负责什么，二者如何通信或协调（leader、lease、client 的作用，以文档和代码为准）。
3. **业务定时任务怎么写**：
   - 在 `module_task/` 中如何编写任务函数
   - 如何注册，如何通过后台管理界面或 SQL 配置调度
   - 参照 `file_task.py`、`scheduler_test.py` 给出真实示例
   - 明确写出：业务后台任务写在 `module_task/`，不自行另起调度
4. **前端检查命令**：从 `ruoyi-fastapi-frontend/vue3/web/package.json` 的 scripts 中提取 lint / test / build 命令，原样引用。
5. 只写文档与代码能确认的内容。冲突或不确定处标【待确认】，并同时写出两边的说法和出处。

## 写入规则

- 只改 `## 启动命令与定时任务` 这一节，其他部分保持不动。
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

- 列出所有【待确认】条目。
- 提示用户：这里整理出的启动命令和前端检查命令，应同步填入 `AGENTS.md` 的「命令」一节，替换其中的【待补】。
