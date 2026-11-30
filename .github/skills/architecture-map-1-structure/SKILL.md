---
name: architecture-map-1-structure
description: "生成或更新 docs/architecture-map.md 第一部分：代码分区与可复用能力"
disable-model-invocation: true
---
生成（或更新）`docs/architecture-map.md` 的「第一部分：代码分区与可复用能力」。

## 输入

- 源码本身，**以源码为准**。
- `ruoyi-fastapi-backend/docs/codemap/dot/*/packages_*.dot`：模块边界和依赖方向。
- 需要类关系时，再读对应模块的 `classes_*.dot`。按需读取，不要一次读入全部。
- 不要读 `docs/codemap/svg/`（仅供人工查看）。
- 先读 `ruoyi-fastapi-backend/docs/codemap/README.md` 的生成信息表，记下各模块对应的源码提交。

## 要求

1. 按以下分区组织：底座 / 系统管理 / 身份中心 / 代码生成器 / 任务调度 / 插件 / CLI / 应用装配。
2. 每个分区写：
   - 目录职责（一句话）
   - 对外可复用能力（装饰器、依赖项、工具函数、统一响应、分页、日志、字典、鉴权等），每项给出所在文件路径
3. 只写从代码里确认的内容。不确定的标【待确认】，不要猜。
4. 每条结论必须带真实文件路径。
5. 不分析 `plugins/ai`、`plugins/examples`（冻结区候选）。
6. 篇幅控制在 200 行内，表格优先。

## 写入规则

- 如果 `docs/architecture-map.md` 已存在，只改本部分，保留其他部分不动。
- 不存在则新建，并为第二、三部分留好标题占位：
  - `## 新增一个标准业务模块的步骤清单`
  - `## 启动命令与定时任务`

## 版本头（自动维护）

先在终端运行以下命令取得信息：

```powershell
git rev-parse --short HEAD
git branch --show-current
Get-Date -Format 'yyyy-MM-dd'
git status --porcelain -- ruoyi-fastapi-backend ruoyi-fastapi-frontend
```

文件开头必须有如下版本头。文件不存在时整体新建（第 2、3 行的状态写 `未生成`）；已存在时**只更新第 1 行**，不动第 2、3 行：

```markdown
# Architecture Map

> 维护规则：**改了结构就更新本文件**（新增、删除、移动模块或包，或改变分层和依赖）。
> 机械事实见 `ruoyi-fastapi-backend/docs/codemap/`，本文件记录约定和判断。

| 部分 | 生成日期 | 源码提交 | 状态 |
|---|---|---|---|
| 1 分区与可复用能力 | YYYY-MM-DD | `<short-sha>`（`<branch>`） | 最新 |
| 2 新增业务模块清单 | 未生成 | - | 未生成 |
| 3 启动命令与定时任务 | 未生成 | - | 未生成 |
```

- 日期和提交用上面命令的实际输出填写，不要编造。
- 若 `git status --porcelain` 有输出，状态写 `最新（含未提交改动）`。
- 不要把版本头写成单一的"全文件日期"，必须按部分分行，因为各部分是分别生成的。

## 完成后

- 列出所有标了【待确认】的条目。
- 逐条自检文中提到的路径、函数名是否真实存在，列出不存在的项并修正。
