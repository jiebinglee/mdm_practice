---
name: architecture-map-2-new-module
description: "生成或更新 docs/architecture-map.md 第二部分：新增标准业务模块的步骤清单"
disable-model-invocation: true
---
在 docs/architecture-map.md 中生成（或更新）「新增一个标准业务模块的步骤清单」。

## 样板
以 ruoyi-fastapi-backend/module_admin 里的 post（岗位）模块为样板，从它的真实文件出发逐步归纳，不要凭通用经验编写。

## 内容要求
清单覆盖以下每一项，**每一步都写出 post 模块里对应的真实文件路径作为示例**：
- 后端涉及的目录和文件（controller / service / dao / entity 下的 do、vo）。
- 路由如何注册（具体到注册位置和写法）。
- 权限标识如何定义和使用，菜单 SQL 如何配置（给出 post 模块对应的 SQL 位置）。
  - 本项目仅使用 PostgreSQL，MySQL 相关内容是待清理的历史残留。示例只引用 PostgreSQL 版本的 SQL 文件。
  - 如果菜单 SQL 目前只存在于 MySQL 版本文件里，写出该文件路径，并标注【待确认：该文件为 MySQL 语法，PostgreSQL 版本待定】。
  - 不要引用 MySQL 文件作为推荐做法，也不要顺手清理、修改任何 MySQL 残留（清理范围见 backlog D-02）。
- 表结构如何建立（说明当前项目的实际做法；若与 alembic / SQL 脚本的决策未定相关，标【待确认】）。
  - 不要新增 alembic 迁移文件，不要补 versions/。
- 前端（ruoyi-fastapi-frontend/vue3/web）要改哪里：API 文件、页面、路由、菜单、权限指令。
- 测试放哪里：单元/服务测试放 ruoyi-fastapi-backend/tests，浏览器 E2E 放 ruoyi-fastapi-test，给出可参照的现有测试。
- 提交前必须运行的检查命令。
  - 命令只引用 AGENTS.md 或 package.json、pyproject.toml 里实际存在的；AGENTS.md 里仍是【待补】的，标【待确认】，不要自己编。

## 格式
- 用有序步骤列表，每步一行结论加一行路径示例。
- 最后附一个「容易漏的地方」小节，只写从 post 模块代码里实际观察到的联动点（例如某处必须同步修改，否则运行时报错）。
- 不确定的标【待确认】，不要猜。

## 写入规则
- 只改 `## 新增一个标准业务模块的步骤清单` 这一节，其他部分保持不动。
- 如果 docs/architecture-map.md 不存在，先提示用户运行 /architecture-map-1-structure，不要自行新建整份文件。

## 更新版本头（自动）
内容写完后，在 PowerShell 终端依次运行：
- `git rev-parse --short HEAD`
- `git branch --show-current`
- `Get-Date -Format 'yyyy-MM-dd'`
- `git status --porcelain -- ruoyi-fastapi-backend ruoyi-fastapi-frontend`

然后只更新文件开头版本表中 **2 新增业务模块清单** 那一行：日期、`<short-sha>（<branch>）`、状态填实际值；
有未提交改动时状态写 `最新（含未提交改动）`。无未提交改动时状态写 `最新`。不要改其他行，不要编造数值。
若文件开头没有版本表，提示用户先运行 /architecture-map-1-structure。

## 完成后
- 列出所有【待确认】条目。
- 自检文中所有路径是否真实存在。
- 提示用户：建议真的照着清单建一个 demo 模块走一遍，走不通的地方就是地图错误，应记入 docs/playbook.md 踩坑表。
