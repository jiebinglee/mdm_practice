# Tasks

> 每组一个提交（`refactor:`／`chore:`／`ci:`／`docs:` 前缀，见 AGENTS.md）。每组提交前在 `ruoyi-fastapi-backend` 下运行该组列出的 pytest 路径与 `ruff check .`。
> 基线：开工前先跑一次 `python -m pytest tests -q -m 'not browser and not native and not integration' --strict-markers`，记录通过数与已有失败项，后续对比。

## 1. 数据源配置与连接（底座 config/common）

- [ ] 1.1 `config/env.py`：`db_type` 收窄为 `Literal['postgresql']`，`sqlglot_parse_dialect` 固定 `postgres`；新增用例验证 `db_type=mysql` 加载失败且错误指向 `db_type`（`tests/config/test_database_settings.py`）
- [ ] 1.2 `config/database.py`：删除 MySQL 驱动适配器、`init_command` 分支和 MySQL 时区查询；`tests/config/test_database_registry.py`、`test_database_ssl.py` 中 MySQL 专用用例删除（PG 对应：驱动 URL、超时键、SSL 用例已存在，逐项核对后删），以 mysql 为样例的改为 postgresql；运行 `python -m pytest tests/config -q` 通过
- [ ] 1.3 `common/types.py`：删除 `DbUtcDateTime` 的 MySQL 分支与 `dialects.mysql` 导入；`tests/common/test_types.py` 去掉 mysql 参数化，保留 postgresql/sqlite；运行 `python -m pytest tests/common -q` 通过
- [ ] 1.4 `config/scheduler/job_execution.py` 注释去掉 MySQL 字样；`.env.dev.example`、`.env.prod.example`、`.env.dockerpg.example` 的 `db_type` 说明与样例改为仅 postgresql（端口 5432）；`tests/config/test_environment_templates.py` 去掉 dockermy 与 `MYSQL_ROOT_PASSWORD` 分支后通过

## 2. 系统管理 DAO 与实体

- [ ] 2.1 `module_admin/dao/notice_dao.py`、`module_admin/dao/job_runtime_dao.py` 删除 MySQL insert 分支与导入；运行 `python -m pytest tests/module_admin -q` 通过
- [ ] 2.2 `module_admin/entity/do/role_do.py`、`notice_do.py` 去掉按 `db_type` 的条件，固定 `SmallInteger`／`LargeBinary`；删除 `tests/module_identity/conftest.py` 中 MySQL TINYINT 的 SQLite 编译钩子并把 `db_type` 改为 postgresql；运行 `python -m pytest tests/module_identity tests/module_admin -q` 通过
- [ ] 2.3 用 `git grep -n -i mysql -- ruoyi-fastapi-backend/module_admin` 确认无残留

## 3. 代码生成器

- [ ] 3.1 `common/constant.py` 删除 `GenConstant` 中以 `'mysql'` 为键的类型映射；`module_generator/dao/gen_dao.py` 删除 MySQL 元数据适配器与相关说明
- [ ] 3.2 `utils/gen_util.py`、`utils/time_util.py`、`utils/template_util.py` 删除 MySQL 专属规则（TIME 时长确认、`fsp` 关键字、datetime/timestamp 判断），PG 路径不变
- [ ] 3.3 同步测试：`tests/module_generator/`（`test_gen_service.py`、`test_generated_time_contract.py`、`dao/test_gen_dao.py`）、`tests/utils/test_template_util.py`、`tests/utils/test_time_util.py` 中 mysql 样例改为 postgresql，MySQL TIME 专用用例删除（核对 PG 时间契约用例仍覆盖 instant/date/time）；运行 `python -m pytest tests/module_generator tests/utils -q` 通过

## 4. 插件平台严格模式与自带插件

- [ ] 4.1 `plugins/core/manifest/schema.py`：`compatibility.databases` 收窄为 `postgresql`；`tests/plugins/core/validation/test_manifest.py`、`tests/plugins/core/discovery/test_scanner.py` 改为 postgresql，并新增"声明 mysql 校验失败"用例
- [ ] 4.2 `plugins/core/lifecycle/script.py` 方言目录只保留 `postgresql`；`plugins/core/validation/structure.py` 新增规则：清单登记路径或包内目录出现 `migrations/mysql`、`seeds/mysql` 时报错并给出路径，同时改写 MySQL `DATETIME(3)` 建议文案；新增对应用例
- [ ] 4.3 `plugins/core/management/dao/release_dao.py` 删除 MySQL insert 分支；`tests/sql/test_plugin_release_schema.py` 去掉 mysql 方言参数化
- [ ] 4.4 改写 `tests/plugins/core/lifecycle/test_migration.py`、`test_seed.py`、`test_script.py`：验证 postgresql 目录与通用脚本被执行、mysql 目录被拒绝；`tests/plugins/native/test_native_bundle_build.py` 改用 `migrations/postgresql`
- [ ] 4.5 自带插件：删除 `plugins/ai/migrations/mysql/`、`plugins/ai/seeds/mysql/`、`plugins/examples/python/task_demo/migrations/mysql/`；两个 `plugin.yaml`、`release-files.json`、README 只保留 postgresql；`plugins/ai/utils/ai_util.py` 存储引擎只保留 postgresql、未知类型抛错、schema 固定 `public`；同步 `tests/plugins/sample_plugins/test_ai_plugin.py`、`tests/plugins/examples/test_task_demo.py`
- [ ] 4.6 `cli/runtime/plugin/scaffold/v2.py` 示例路径与安装说明改为 PostgreSQL；同步 `tests/cli/runtime/plugin/test_runtime_scaffold_v2.py`
- [ ] 4.7 `docs/plugin_development.md`、`docs/plugin_migration_failure_runbook.md` 改为仅 PostgreSQL，并写明严格模式下 mysql 声明与目录会被拒绝；运行 `python -m pytest tests/plugins tests/sql tests/cli/runtime/plugin -q -m 'not native and not integration'` 通过

## 5. CLI 环境与运维脚本

- [ ] 5.1 `cli/metadata/option_specs.py` 删除 `dockermy`；同步 `tests/cli/root/test_bootstrap.py`、`test_effective_environment.py`、`tests/cli/runtime/test_app_runtime.py`、`tests/cli/tui/adapters/*`、`tests/cli/wizard/test_prod_check.py`、`tests/plugins/core/runtime/test_startup.py`（dockermy → dockerpg，mysql → postgresql）；运行 `python -m pytest tests/cli tests/plugins/core/runtime -q` 通过
- [ ] 5.2 `scripts/verify_timezone_database.py`、`scripts/plugin_release_integration.py` 只接受 postgresql、移除 pymysql/asyncmy 引用；`scripts/migrate_job_fields.py` 只保留 PostgreSQL 路径；同步 `tests/plugins/integration/test_harness_safety.py`（删 mysql 参数化，保留 postgresql）、`tests/scheduler_helpers.py` 注释；运行 `python -m pytest tests/plugins/integration/test_harness_safety.py -q` 通过
- [ ] 5.3 `docs/cli_usage.md`、`docs/scheduler_worker.md`、`docs/transport_crypto_config.md`、`docs/environment-secrets.md` 去掉 dockermy 与 MySQL 说明

## 6. 依赖与部署资产

- [ ] 6.1 确认 `git grep -n -i -E "asyncmy|pymysql|dialects\.mysql" -- ruoyi-fastapi-backend` 无代码引用后，`requirements.txt` 改为与 `requirements-pg.txt` 相同内容；在当前虚拟环境卸载 asyncmy/PyMySQL 后运行 CI 常规 pytest 集合，确认无导入失败
- [ ] 6.2 删除 `docker-compose.my.yml`、`ruoyi-fastapi-backend/Dockerfile.my`、`ruoyi-fastapi-backend/.env.dockermy.example`、`ruoyi-fastapi-backend/sql/ruoyi-fastapi.sql`、`ruoyi-fastapi-frontend/vue3/web/bin/nginx.dockermy.conf`
- [ ] 6.3 前端 `vue3/web/tests/plugins/pluginProxy.test.js` 去掉 dockermy 检查；在 `vue3/web` 下运行 `pnpm run format:check`、`pnpm run test` 通过
- [ ] 6.4 `cli/tui/copy/fragments.py` 提示语核对（两文件均为 PG 后无需区分）；`tests/cli/tui/test_tui_command_app.py` 通过

## 7. 测试编排与 CI

- [ ] 7.1 删除 `ruoyi-fastapi-test/docker-compose.test.my.yml`；`prepare_e2e_compose.py` 的 `--database` 只接受 postgresql；`test_browser_harness.py` 改用 PG 服务样例；`ruoyi-fastapi-test/README.md` 去掉 MySQL 编排与"两份初始化脚本菜单数量一致"描述；在 `ruoyi-fastapi-test` 下 `python -m pytest test_browser_harness.py -q` 通过
- [ ] 7.2 `.github/scripts/check_compose.py`、`ci_plan.py` 去掉 my 组合；`.github/workflows/ci-integration.yml`、`ci-e2e.yml`、`ci-backend.yml` 删除 MySQL 服务、参数与矩阵（网络冒烟改为 PostgreSQL 数据源）；`scripts/check-all.sh` 描述同步；在仓库根目录运行 `python -m pytest .github/tests -q` 通过

## 8. 文档、指令与收尾

- [ ] 8.1 根 `README.md`、`docs/project-release-guide.md`、`docs/architecture-map.md`（D2 改为已解决）、`docs/vibe-coding-methodology.md`（§7 #1、§8）、`docs/playbook.md`、`tree.txt` 改为仅 PostgreSQL；CHANGELOG 不改
- [ ] 8.2 `.github/instructions/backend.instructions.md`、`sql.instructions.md`、`.github/skills/architecture-map-2-new-module`、`architecture-map-3-runtime` 删除"MySQL 残留不顺手清理"类过渡描述
- [ ] 8.3 AGENTS.md 删除"OpenSpec 尚未启用"与"MySQL 残留暂不处理"两条过渡条款，"何时走 OpenSpec"改为直接使用 OpenSpec skills（T-25）；backlog D-02、T-21、T-25 更新状态
- [ ] 8.4 用 `ruoyi-fastapi-backend/docs/codemap/generate.ps1` 重新生成 Pyreverse 产物，人工更新 codemap README 的生成信息

## 9. 集成验收

- [ ] 9.1 `git grep -n -i -E "mysql|asyncmy|pymysql|dockermy|\.my\.yml|Dockerfile\.my"` 只剩：CHANGELOG/backlog 等历史记录、D3 登记的插件拒绝规则及其测试、本变更目录；逐条列出例外
- [ ] 9.2 后端：`ruff check .` 与 CI 常规 pytest 集合通过，结果与基线对比（只减少 MySQL 用例，无新增失败）
- [ ] 9.3 提交门禁：仓库根目录 `python -m pre_commit run --all-files` 通过
- [ ] 9.4 运行时：`ruoyi app run --env=dev` 与 `ruoyi job worker --env=dev` 在本机 PostgreSQL 上启动，Worker 取得租约；后台执行一次种子任务"系统默认（无参）"成功
- [ ] 9.5 `openspec validate remove-mysql-support --strict` 通过

## Workflow follow-up

- 用户评审通过、上述任务完成后执行 archive，把两份 spec 合并进 `openspec/specs/`。
- 在 docs/playbook.md 第 10 节记录本次首次走 OpenSpec 的摩擦点（指令是否生效、tasks 粒度、提交习惯）。
