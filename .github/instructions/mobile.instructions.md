---
description: "编写或修改 Vue3 uni-app 移动端页面、API、状态、跨端样式、pages/manifest 配置时使用。"
applyTo: "ruoyi-fastapi-frontend/vue3/mobile/**/*.{vue,js,ts,scss,css},ruoyi-fastapi-frontend/vue3/mobile/src/{pages,manifest,theme}.json"
---

# 移动端编码规范（Vue3 + uni-app）

移动端不套用 PC 的 Element Plus、Vue Router、views 目录或权限指令；共用后端契约与安全原则，不共用平台实现。总则见 [AGENTS.md](../../AGENTS.md)，测试见 [测试规范](testing.instructions.md)。

## 1. 结构与跨端能力

- 新业务沿用组合式 API／`<script setup>`，现有 JS／TS 文件保持语言与相邻风格，不批量重写旧组件。
- 页面放 `src/pages/` 并按已有 [pages 配置](../../ruoyi-fastapi-frontend/vue3/mobile/src/pages.json) 注册；API、utils、plugins、store 各司其职，状态复用 [Pinia 入口](../../ruoyi-fastapi-frontend/vue3/mobile/src/store/index.js)，不恢复 Vue2 或另建状态体系。
- 使用 uni-app 的 view／text／image 等组件与平台 API，不直接依赖 DOM、浏览器 storage、Element Plus 或 PC 路由。
- 平台专用行为按条件编译／能力检测隔离；说明支持 H5、微信小程序或 App 的范围，不因 package 声明脚本就声称全部平台已验证。
- 样式沿用现有 Tailwind／uni.scss／主题方案，考虑安全区、软键盘、长文本和触控尺寸；平台差异用目标端验证，不引入新 UI 依赖。

## 2. 请求、会话与页面行为

- 业务请求经 `src/api/` 调用 [移动 request](../../ruoyi-fastapi-frontend/vue3/mobile/src/utils/request.js)，上传／下载复用已有封装，不复制 PC 拦截器或在页面直接调用 uni.request。
- 字段别名、方法、分页、响应和错误与后端一致；令牌、加解密、时区、会话过期复用现有机制，不硬编码密钥或接口主机。
- 权限／登录复用已有 [permission](../../ruoyi-fastapi-frontend/vue3/mobile/src/permission.js)、store／plugins 能力；前端只是交互辅助，必须有后端鉴权。
- 按需要使用 onLoad／onShow／onHide／onUnload 等生命周期；页面返回／隐藏时清理订阅、定时器及不再需要的请求，不重复注册监听。
- loading／下拉刷新在失败时也收尾；搜索重置分页，加载更多防重复请求并正确判断无更多，避免旧查询混入新列表。
- 表单按已有移动校验方式检查必填、长度和格式；提交防连点，破坏性操作确认；复用 toast／modal，不重复错误提示。
- 时刻用已有时间工具和 UTC／展示时区契约，不用无时区字符串猜服务端时刻，不记录令牌和个人资料。

## 3. 交付检查

- 命名与格式遵守相邻代码及包内 Prettier 配置，不全库格式化；独立组件 PascalCase，变量／函数 camelCase，CSS 类 kebab-case。
- 在移动包目录运行 `pnpm run format:check`、`pnpm run test`；当前无 lint 脚本，测试不代表全部页面／平台覆盖。
- 涉及平台能力／打包配置时，从 [package.json](../../ruoyi-fastapi-frontend/vue3/mobile/package.json) 选对应 build:h5／build:mp-weixin／build:app 等脚本，报告目标端及未验证平台；构建成功不等于真机验证成功。