---
description: "编写或修改 PC 管理端 Vue3 页面、组件、API、JavaScript 与样式时使用；移动端使用 mobile 规范。"
applyTo: "ruoyi-fastapi-frontend/vue3/web/**/*.{vue,js,ts,scss,css}"
---

# PC 前端（Vue 3）编码规范

只用于 PC 端；移动端遵守 [移动端规范](mobile.instructions.md)，测试遵守 [测试规范](testing.instructions.md)。总则以 [AGENTS.md](../../AGENTS.md) 为准，约束本次新增和修改，不授权全库迁移。

## 1. 技术约定

- 新业务使用 Vue 3 **组合式 API + `<script setup>`**；现有组件只做必要修改，不批量迁移 Options API。
- 语言是 JavaScript（web 的 package.json 没有 TypeScript 依赖）：新文件用 `.js` / `.vue`，不擅自引入 TypeScript。
- 普通管理页用 Element Plus，图标沿用现有写法（如 `icon="Search"`）。
- package.json 里另有 ant-design-vue 与 @ant-design/icons-vue，现有用途【待确认】；已有的专用 UI、编辑器按原用途复用，新页面不新增 UI 选型，也不引入未讨论的依赖。
- 状态管理用 Pinia，包管理用 pnpm（版本以 package.json 的 `packageManager` 为准）。
- `ref`、`reactive`、`toRefs`、`getCurrentInstance` 由自动导入提供，页面里不再手写 import（岗位页即如此）。

## 2. 目录与样板

```
src/
├─ api/        # 接口请求，按模块分文件（如 api/system/post.js）
├─ views/      # 页面，目录与后端菜单路径对应（如 views/system/post/index.vue）
├─ components/ # 通用组件
├─ store/      # Pinia
├─ router/     # 路由（动态菜单由后端下发，非必要不改）
├─ directive/  # 自定义指令（如 v-hasPermi）
├─ plugins/    # 全局能力（modal、download、tab、cache 等）
└─ utils/      # 工具函数
```

- 新增业务页面放 `views/<模块>/<功能>/index.vue`，接口放 `api/<模块>/<功能>.js`，一一对应。
- 标准样板：[岗位页面](../../ruoyi-fastapi-frontend/vue3/web/src/views/system/post/index.vue) + [岗位接口](../../ruoyi-fastapi-frontend/vue3/web/src/api/system/post.js)（搜索表单 + 工具栏 + 表格 + 分页 + 新增/修改弹窗 + 删除/导出）。新页面先照抄它的结构。
- 页面组件名写在 `<script setup name="Post">`，大驼峰，与菜单路由 name 一致。
- 只在本页面用的子组件放同模块目录；确属通用的才放 `components/`。

## 3. 命名

| 对象 | 规则 | 示例 |
|---|---|---|
| 页面/组件文件 | 页面用 `index.vue`，组件大驼峰 | `UserDialog.vue` |
| 变量、函数 | 小驼峰 | `getList`、`queryParams` |
| 页面内处理函数 | 沿用样板 | `handleQuery`、`handleAdd`、`handleUpdate`、`handleDelete`、`handleExport`、`submitForm`、`cancel`、`reset` |
| 常量 | 全大写下划线 | `MAX_UPLOAD_SIZE` |
| API 函数 | 动词 + 对象 | `listPost`、`getPost`、`addPost`、`updatePost`、`delPost` |
| 路由 name | 遵循既有菜单／路由契约，不自行推算或硬改 | `User` |
| CSS 类名 | kebab-case | `search-form` |

## 4. 接口请求

- 普通业务请求通过 API 函数和 [统一 request](../../ruoyi-fastapi-frontend/vue3/web/src/utils/request.js)（`import request from '@/utils/request'`）；组件里不另建 axios 或 fetch。
- 下载、上传、流式等复用已有的专用封装（如 `proxy.download`），不机械套 JSON。
- 不修改 `utils/request.js` 中的拦截器逻辑（Token、错误提示、401 处理），确需修改先说明。
- 接口路径、参数名、字段名（含驼峰）必须与后端 VO 一致；对接新接口前先看后端 controller 与 vo。
- loading 在 `.finally()` 或等价收尾中复位：失败时页面不能一直转圈（岗位样板只在成功分支复位，新代码不照抄这一点）。
- 要防重复提交，以及过期查询覆盖新结果。
- 请求层已经提示的错误不重复提示，也不静默失败：除"用户取消确认弹窗"外不写空 `catch`。
- 删除、批量操作前使用确认弹窗（`proxy.$modal.confirm`），成功提示用 `proxy.$modal.msgSuccess`。

## 5. 权限控制

- 按钮级权限用 `v-hasPermi="['system:post:add']"`，角色用 `v-hasRole`；权限标识必须与后端接口标识完全一致。
- 普通管理菜单、路由由后端下发，component 与页面位置要精确一致；同时考虑菜单、按钮与角色授权。不硬写路由绕过权限。
- 新增页面需要的菜单 SQL，按 [SQL 规范](sql.instructions.md) 交付；结构或种子数据变更先出方案，不自行落迁移脚本。
- 编辑前先查详情的页面，同时考虑详情接口的权限。
- 隐藏按钮不替代后端鉴权。

## 6. 组件与响应式

- 组件单一职责；300 行仅作评审提示而非硬阈值，按业务边界拆分，不为凑行数制造抽象。
- 响应式：基本类型用 `ref`；表单、查询对象放进 `reactive` 再 `toRefs`（样板写法）；解构 props／reactive 必须用 `toRefs` 以保持响应性。
- 不直接修改只读 props；跨组件用 props／emit 或既有 store。
- `v-for` 必须带稳定唯一的 `key`；不要在同一元素上同时用 `v-for` 和 `v-if`。
- 模板中不写复杂表达式，复杂逻辑用 `computed` 或方法。
- 定时器、事件、订阅在对应生命周期（`onUnmounted` 等）清理；缓存页面考虑激活／停用。
- 界面要覆盖加载、空、失败和成功四种状态。
- 样式用 `scoped`；颜色、间距沿用项目的 SCSS 变量或 Element Plus 主题变量，不随意写死色值。
- 禁止用 `v-html` 渲染不可信内容；富文本、Markdown 沿用项目已有的安全净化能力（依赖中有 dompurify）。
- 无障碍：表单提供标签，图标按钮有可识别的名称，不只靠颜色表达状态。

## 7. 字典、表单与表格

- 状态、类型等枚举优先用项目已有的字典机制（`proxy.useDict('sys_normal_disable')` + `<dict-tag>`），不要在页面里写死选项。
- 表单必须配置校验规则（`rules`），提交前调用表单校验；新增、修改打开弹窗前先 `reset()`。
- 表格分页使用项目已有的分页组件与 `queryParams`（`pageNum`、`pageSize`）约定。
- 搜索时重置页码；重置筛选后重新查询。
- 附件复用现有上传与业务附件组件。
- 时刻展示复用已有时间工具（如 `parseTime`）与展示时区，不猜测无时区的字符串；日期按日期契约处理。

## 8. 代码风格

- 遵守包内 [Prettier 配置](../../ruoyi-fastapi-frontend/vue3/web/.prettierrc.json) 与 [FORMATTING.md](../../ruoyi-fastapi-frontend/vue3/web/FORMATTING.md)：2 空格、单引号、无分号、行宽目标 100、LF、多属性标签每个属性独占一行。
- 只格式化本次改动的文件，不全库格式化；在 `vue3/web` 下用 `pnpm exec prettier --write <文件>`（与包管理用 pnpm 一致；需先按 playbook §5.1 设置 PATH）。
- 函数声明沿用页面现有的 `function handleXxx()` 写法；函数上方可写一行 `/** 中文说明 */`，不写复述代码的注释。
- 当前没有 lint 脚本，不宣称 ESLint 已接入，不添加 `eslint-disable`；格式检查不验证类型、权限或业务，测试也不自动覆盖所有页面。
- 禁止遗留 `console.log` 和被注释掉的废弃代码。
- 文案保持中文，与现有界面一致；错误提示用项目封装的 `proxy.$modal`（或 Element Plus 的 `ElMessage`）。

## 9. 完成后自检

- 在 PC 包目录执行 `pnpm run format:check`、`pnpm run test`、`pnpm run build:prod`；新用例要确认被包内入口收集。
- 提交前在仓库根目录运行 `python -m pre_commit run --all-files`（只检查 Ruff 与 Prettier，不自动修复，见 [playbook §5.2](../../docs/playbook.md#52-轻量提交门禁t-20)）。
- pnpm／Node 不在 PATH 时按 [playbook §5.1](../../docs/playbook.md#51-本机环境与验证清单) 配置；PowerShell 不用 `&&` 串联。
- E2E 只用专用环境；未运行的检查如实说明。
