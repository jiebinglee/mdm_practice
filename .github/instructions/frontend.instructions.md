---
applyTo: "ruoyi-fastapi-frontend/**/*.{vue,js,ts,scss,css}"
---

# 前端（Vue 3 + Element Plus）编码规范

## 1. 技术约定

- Vue 3 **组合式 API + `<script setup>`**，禁止新增 Options API 组件。
- 语言以项目现状为准：若项目为 JavaScript 则保持 JS，不要擅自引入 TypeScript；若已使用 TS 则必须写类型。
- UI 库只用 Element Plus（已全局/按需引入的方式照旧），图标沿用项目现有的图标方案，不再引入第二套 UI 库。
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
| 路由 name | 与菜单路径一致，大驼峰 | `User` |
| CSS 类名 | kebab-case | `search-form` |

## 4. 接口请求

- 所有请求必须通过 `api/` 下的函数发出，使用项目封装的 `request`，**组件里禁止直接写 axios 或 fetch**。
- 不要修改 `utils/request.js` 中的拦截器逻辑（Token、错误提示、401 处理），确需修改先说明。
- 接口路径、参数名、字段名（含驼峰）必须与后端 VO 一致；对接新接口前先看后端 controller 与 vo。
- 请求期间设置 loading，失败时给出提示，不得静默失败。
- 删除、批量操作前使用确认弹窗（沿用项目已有的确认交互封装）。

## 5. 权限控制

- 按钮级权限使用 `v-hasPermi="['system:post:add']"`，角色使用 `v-hasRole`，权限标识必须与后端接口标识完全一致。
- 菜单、路由由后端动态下发，新增页面需同时有对应菜单 SQL，前端不要硬写路由绕过权限。

## 6. 组件与响应式

- 单文件建议不超过 300 行，过长就拆子组件或抽取 `composables`。
- 基本类型用 `ref`，对象用 `reactive`；解构 `reactive`/props 用 `toRefs`，避免丢失响应性。
- `v-for` 必须带稳定唯一的 `key`；不要在同一元素上同时用 `v-for` 和 `v-if`。
- 模板中不写复杂表达式，复杂逻辑用 `computed` 或方法。
- 定时器、事件监听、订阅必须在 `onUnmounted` 中清理。
- 样式用 `scoped`；颜色、间距沿用项目的 SCSS 变量或 Element Plus 主题变量，不随意写死色值。
- 禁止用 `v-html` 渲染不可信内容。

## 7. 字典、表单与表格

- 状态、类型等枚举优先使用项目已有的字典机制（`useDict` + `dict-tag`），不要在页面里写死选项。
- 表单必须配置校验规则（`rules`），提交前调用表单校验。
- 表格分页使用项目已有的分页组件与 `queryParams`（`pageNum`、`pageSize`）约定。
- 日期时间展示使用项目已有的工具函数（如 `parseTime`）。

## 8. 代码风格

- 遵循项目 ESLint / Prettier 配置；不用 `eslint-disable` 绕过检查（需写明理由）。
- 禁止遗留 `console.log` 和被注释掉的废弃代码。
- 文案保持中文，与现有界面一致；错误提示用 Element Plus 的 `ElMessage`（或项目封装的 `$modal`）。

## 9. 完成后自检

```bash
cd ruoyi-fastapi-frontend
pnpm lint          # 如项目已配置
pnpm build:stage   # 确认能正常构建
```
