# 环境配置与密钥安全

## T-18 审计结论（2026-11-29）

仓库公开前后的后端四份环境配置曾包含固定传输加密私钥，开发配置还包含固定 JWT 密钥；数据库口令为固定示例值。用户确认这些配置仅用于本机开发／演示，没有用于本机以外的真实部署或真实数据。未连接外部服务验证凭据有效性，审计不记录任何原密钥值。

后端仅提交 [.env.dev.example](../.env.dev.example)、[.env.prod.example](../.env.prod.example)、[.env.dockerpg.example](../.env.dockerpg.example)、[.env.dockermy.example](../.env.dockermy.example)。原环境文件取消 Git 跟踪但保留本机内容，现有本地覆盖不改动。前端四份环境文件和两份 docker.env 未发现私钥或真实凭据，继续保留。MySQL 遗留配置只作同等密钥隔离，不新增支持或提前清理。

**这不是历史清理或密钥轮换。** 旧值仍可从历史提交、克隆及旧镜像取得；删除当前文件不能撤销泄露。旧本机配置仍须在后续使用前更换，不得复制到真实部署。如实际使用情况发生变化，立即撤销／轮换受影响凭据，再评估历史清理；本任务不执行历史重写或远程推送。

## T-18 收尾复核（2026-11-30）

- 已核对 T-20 完成记录：原全量 Ruff 的 25 项 lint 问题与 11 个文件格式问题已修复。本次按现有 CI 范围（后端、E2E 测试目录、CI 脚本及测试）再次执行 Ruff lint／format，全部通过，975 个文件格式无须修改。
- Git 仅跟踪后端四份环境模板，四份原环境配置及开发本地覆盖均命中忽略规则；本次未读取或修改本机密钥。
- 本次配置模板隔离测试 23 项、CI 契约测试 29 项，共 52 项通过；Compose 相关用例仅静态读取配置或拦截子进程，不调用真实 Docker。
- **用户决定：公司电脑权限不允许使用 Docker，本项目暂不采用 Docker。** 真实 Compose 解析、镜像构建与容器运行不纳入当前 T-18 验收，不因未执行而继续阻塞；不将其记为验证通过。现有 Docker 文件、CI 配置和静态测试保留，不在本任务中删除或改造；如以后恢复采用，须重新核验容器配置与密钥注入。

T-18 按上述本机开发／演示范围完成。此结论不代表密钥已轮换、历史已清理、真实部署安全验收已通过或其他 E2E 环境任务已完成。

## 首次本机启动

工作目录：后端根目录。只在目标不存在时复制模板，不覆盖已有配置：

```powershell
if (-not (Test-Path .env.dev)) { Copy-Item .env.dev.example .env.dev }
```

在本机原环境文件或对应本地覆盖中填写：

- `DB_SOURCES` 中数据库密码：替换 `REPLACE_WITH_DATABASE_PASSWORD`，数据库应为 PostgreSQL。
- `JWT_SECRET_KEY`：用安全随机源生成至少 32 字节的独立值，保持同一部署各 Web 进程一致；空值会逐进程随机生成，重启后旧令牌失效，不能把这种回退当作部署配置。
- `TRANSPORT_CRYPTO_PUBLIC_KEY`／`TRANSPORT_CRYPTO_PRIVATE_KEY`：生成独立、匹配的 RSA 密钥对；同时更换 `TRANSPORT_CRYPTO_KID`。模板保留 `enabled=true`、`mode=optional`，缺少密钥时 Web 启动校验会拒绝，不会静默关闭安全功能。
- 若启用 OIDC，再配置其签名密钥加密密钥、Token Pepper 及相关设置，不使用空占位符。

密钥生成及轮换流程见 [传输层加解密配置说明](transport_crypto_config.md)。密钥只能写入被忽略的本机文件或部署密钥系统，不粘贴进聊天、提交、日志或前端 `VITE_*` 变量。不要提交 PEM 文件。

加载优先级仍为外部环境变量 > 对应本地覆盖 > 原环境文件，复用 [config/env.py](../config/env.py)，不修改底座。正常启动入口仍见 [CLI 文档](cli_usage.md)。

## PostgreSQL Compose 部署（保留参考，当前不采用）

本项目当前不采用 Docker；以下仅保留既有配置的使用说明，不是本机启动要求，也未经真实容器验收。

1. 从容器环境模板创建本机原环境文件，填写独立密钥和数据库连接信息。
2. 根 [docker-compose.pg.yml](../../docker-compose.pg.yml) 的 Web 与 Worker 通过同一 `env_file` 注入配置，默认读取后端原容器环境文件；可用 `RUOYI_ENV_FILE` 指向部署专用文件。Compose 不会自动叠加对应本地覆盖文件，需注入完整配置。
3. 在启动 Compose 的宿主环境中设置 `POSTGRES_PASSWORD`，与后端 `DB_SOURCES` 密码一致；未设置会在解析阶段报错。不得在终端命令历史中直接填写真实口令。已有 PostgreSQL 数据目录不会因修改该变量而自动更新用户密码，须按数据库管理流程另行处理。
4. 后端 [.dockerignore](../.dockerignore) 排除所有环境文件及 PEM；构建不需要密钥，不自动将模板复制成运行配置。配置变更后重建／重新创建容器使新配置生效。单独 `docker run` 也须显式注入完整环境。

Compose 的环境注入不是密钥保险库，有 Docker 管理权限的人可以读取；限制部署文件和 Docker 权限，不把完整 `docker compose config` 输出发送到日志或聊天。Redis 默认示例未启用认证，公开部署前必须另行落实网络隔离及访问控制。

## 测试与审计边界

隔离测试 Compose 引用无密钥模板，并显式注入固定 CI-only JWT、测试库口令和关闭传输加密；这些值只用于隔离测试，不能用于真实部署。现有 [.github/scripts/check_compose.py](../../.github/scripts/check_compose.py) 解析时显式选择模板，不依赖开发机私密配置，也不启动容器。

回归测试见 [tests/config/test_environment_templates.py](../tests/config/test_environment_templates.py)，检查模板空密钥、数据库占位、Git／Docker 忽略及 Compose 注入一致性。本次没有扫描全部历史、验证外部凭据有效性或证明仓库其他位置不存在密钥；不要把配置审计称为完整历史密钥扫描。