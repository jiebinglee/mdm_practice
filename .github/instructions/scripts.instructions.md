---
description: "编写或修改项目 PowerShell 自动化、Python 辅助脚本、生成与环境准备脚本时使用。"
applyTo: "scripts/**,ruoyi-fastapi-backend/scripts/**,ruoyi-fastapi-backend/docs/codemap/*.ps1,ruoyi-fastapi-test/prepare_e2e_compose.py,tree.py,**/*.ps1"
---

# 脚本编码规范

脚本只编排已有能力，不另建业务规则／启动入口。遵守 [AGENTS.md](../../AGENTS.md) 的环境、安全、权限与确认流程；Python 脚本保持相邻风格及适用的后端规范。

- 本机用 Windows PowerShell，参数化路径／环境并说明工作目录；路径正确解析／引用，不把个人工具绝对路径写成通用默认。
- PowerShell 5.1 不用 `&&`；外部命令后检查 LASTEXITCODE，失败停止后续步骤并返回非零码，不用后续成功覆盖失败。
- 不交互提权或收集密码／Token；凭据由环境／既有安全入口提供，输出不泄漏配置；环境准备不默认连开发库做破坏性操作。
- 写入／删除／覆盖前核对目标，危险操作预览或确认，限定允许目录；明确重复运行行为，不意外删除已有数据。
- 批量文本修改先校验基线与唯一命中，明确 UTF-8／换行；不忽略未匹配、不把乱码当真实差异，结束核对 diff。
- 临时文件、日志、构建／测试输出用已有忽略目录并清理，不提交环境文件、密钥、虚拟环境或运行数据。
- 生成产物由生成器更新，不手改 [codemap dot 目录](../../ruoyi-fastapi-backend/docs/codemap/dot/)，生成信息按 README 规则维护。
- 新脚本说明用途、参数、前置依赖、输出、失败与回退，复用已有依赖，不擅自下载安装工具或改机器服务。
- 修改后验证参数／错误路径和实际输出；有数据库／系统副作用的验证用专用环境；语法检查不等于真实操作已验收，无法验证说明限制。