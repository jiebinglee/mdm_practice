---
description: "编写或修改 PC 管理端 Vue3 页面、组件、API、JavaScript/TypeScript 与样式时使用；移动端使用 mobile 规范。"
applyTo: "ruoyi-fastapi-frontend/vue3/web/**/*.{vue,js,ts,scss,css}"
---

# PC 前端（Vue 3）编码规范

只用于 PC 端；移动端遵守 [移动端规范](mobile.instructions.md)，测试遵守 [测试规范](testing.instructions.md)。总则以 [AGENTS.md](../../AGENTS.md) 为准，约束本次新增／修改，不授权全库迁移。

## 1. 技术约定

- 新业务使用 Vue 3 **组合式 API + `<script setup>`**；现有组件只做必要修改，不批量迁移 Options API。
- 语言以项目现状为准：若项目为 JavaScript 则保持 JS，不要擅自引入 TypeScript；若已使用 TS 则必须写类型。
- 普通管理页优先 Element Plus，图标沿用现有方案；已有专用 UI／编辑器按原用途复用，不新增选型或未讨论的依赖。
- 状态管理 Pinia（以项目 `store/` 现状为准）；包管理 pnpm。

## 2. 目录与文件

```
src/
├─ api/        # 接口请求，按模块分文件（如 api/system/user.js）
├─ views/      # 页面，目录与后端菜单路径对应（如 views/system/user/index.vue）
├─ components/ # 通用组件
├─ store/      # Pinia
├─ router/     # 路由（动态菜单由后端下发，非必要不改）
├─ directive/  # 自定义指令（如 v-hasPermi）
└─ utils/      # 工具函数
```

- 新增业务页面放 `views/<模块>/<功能>/index.vue`，接口放 `api/<模块>/<功能>.js`，一一对应。
- 页面和接口文件先参照同模块已有的"列表 + 搜索 + 新增/编辑弹窗 + 删除/导出"典型页面（如用户管理、岗位管理）的写法，保持一致。

## 3. 命名

| 对象 | 规则 | 示例 |
|---|---|---|
| 页面/组件文件 | 页面用 `index.vue`，组件大驼峰 | `UserDialog.vue` |
| 变量、函数 | 小驼峰 | `getList`、`queryParams` |
| 常量 | 全大写下划线 | `MAX_UPLOAD_SIZE` |
| API 函数 | 动词 + 对象 | `listPost`、`addPost`、`updatePost`、`delPost` |
| 路由 name | 遵循既有菜单／路由契约，不自行推算或硬改 | `User` |
| CSS 类名 | kebab-case | `search-form` |

## 4. 接口请求

- 普通业务请求通过 API 函数和 [统一 request](../../ruoyi-fastapi-frontend/vue3/web/src/utils/request.js)，组件不另建 axios／fetch；下载、上传、流式等复用已有专用封装，不机械套 JSON。
- 不要修改 `utils/request.js` 中的拦截器逻辑（Token、错误提示、401 处理），确需修改先说明。
- 接口路径、参数名、字段名（含驼峰）必须与后端 VO 一致；对接新接口前先看后端 controller 与 vo。
- loading 在 finally 或等价收尾中复位，防重复提交与过期查询覆盖；请求层已提示的错误不重复提示，不静默失败。
- 删除、批量操作前使用确认弹窗（沿用项目已有的确认交互封装）。

## 5. 权限控制

- 按钮级权限使用 `v-hasPermi="['system:post:add']"`，角色使用 `v-hasRole`，权限标识必须与后端接口标识完全一致。
- 普通管理菜单、路由由后端下发，component 与页面位置精确一致，同时考虑菜单、按钮与角色授权；不硬写路由绕过权限，SQL 交付遵守迁移待决 D-03，不自行新增迁移文件。
- 编辑先查详情时同时考虑详情权限；隐藏按钮不替代后端鉴权。

## 6. 组件与响应式

- 组件单一职责，300 行仅作评审提示而非硬阈值；按业务边界拆分，不为凑行数制造抽象。
- 按使用方式选择 ref／reactive，解构保持响应性，不直接改只读 props，跨组件用 props／emit 或既有 store。
- `v-for` 必须带稳定唯一的 `key`；不要在同一元素上同时用 `v-for` 和 `v-if`。
- 模板中不写复杂表达式，复杂逻辑用 `computed` 或方法。
- 定时器、事件、订阅在对应生命周期清理，缓存页面考虑激活／停用；界面覆盖加载、空、失败和成功状态。
- 样式用 `scoped`；颜色、间距沿用项目的 SCSS 变量或 Element Plus 主题变量，不随意写死色值。
- 禁止用 `v-html` 渲染不可信内容，富文本／Markdown 沿用安全净化能力；表单提供标签，图标按钮有可识别名称，不只靠颜色表达状态。

## 7. 字典、表单与表格

- 状态、类型等枚举优先使用项目已有的字典机制（`useDict` + `dict-tag`），不要在页面里写死选项。
- 表单必须配置校验规则（`rules`），提交前调用表单校验。
- 表格分页使用项目已有的分页组件与 `queryParams`（`pageNum`、`pageSize`）约定。
- 搜索重置页码，重置筛选后重查；附件复用现有上传与业务附件组件。
- 时刻展示复用已有时间工具（如 parseTime）与展示时区，不猜测无时区字符串，日期按日期契约处理。

## 8. 代码风格

- 遵守包内 [Prettier 配置](../../ruoyi-fastapi-frontend/vue3/web/.prettierrc.json)：2 空格、单引号、无分号、行宽目标 100、LF，不全库格式化。
- 当前无 lint 脚本，不宣称 ESLint 已接入；格式检查不验证类型、权限或业务，测试不自动覆盖所有页面。
- 禁止遗留 `console.log` 和被注释掉的废弃代码。
- 文案保持中文，与现有界面一致；错误提示用 Element Plus 的 `ElMessage`（或项目封装的 `$modal`）。

## 9. 完成后自检

- 在 PC 包目录执行 `pnpm run format:check`、`pnpm run test`、`pnpm run build:prod`；新用例确认被包内入口收集。
- pnpm／Node 不在 PATH 时按 [playbook §5.1](../../docs/playbook.md) 配置；PowerShell 不用 `&&` 串联，E2E 只用专用环境，未运行如实说明。
