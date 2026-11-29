#!/usr/bin/env python3
"""对 mdm_practice 仓库的三份文档应用一组精确替换。

用法（在仓库根目录执行，先 git status 确认工作区干净）：
    python apply_docs_edits.py --dry-run     # 只检查，不写文件
    python apply_docs_edits.py               # 真正写入

涉及文件：
    docs/architecture-map.md               精简第三部分、处理第二部分的【待确认】
    docs/playbook.md                       新增 §5.1 本机环境与验证清单 + 变更记录一行
    ruoyi-fastapi-backend/docs/cli_usage.md  修正过期的 pytest 单文件示例路径

安全措施：每处替换都要求目标文本恰好出现一次，任何一处对不上就整体中止，
不会写入任何文件；已经应用过的修改会被识别并跳过（可重复运行）。
修改完成后请用 git diff 逐处核对。
"""

import argparse
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass


class EditError(Exception):
    pass


class Doc:
    """读取文件并保留 BOM 与换行风格，内部统一用 LF 处理。"""

    def __init__(self, path: Path):
        self.path = path
        raw = path.read_bytes()
        self.bom = raw.startswith(b"\xef\xbb\xbf")
        text = raw.decode("utf-8-sig")
        self.crlf = "\r\n" in text
        self.text = text.replace("\r\n", "\n")
        self.original = self.text
        self.log: list[str] = []

    def replace_once(self, label: str, old: str, new: str) -> None:
        count = self.text.count(old)
        if new in self.text:
            self.log.append(f"  [skipped: already applied] {label}")
        elif count == 1:
            self.text = self.text.replace(old, new)
            self.log.append(f"  [applied] {label}")
        else:
            raise EditError(
                f"{self.path}: '{label}' 目标文本出现 {count} 次（应为 1 次）。"
                "文件可能已被改动，请把该文件的相关段落发给我重新核对。"
            )

    def replace_span(self, label: str, start: str, end: str, new: str, include_end: bool) -> None:
        """替换从 start 到 end 之间的整段；start 与 end 各须恰好出现一次。"""
        if new in self.text:
            self.log.append(f"  [skipped: already applied] {label}")
            return
        if self.text.count(start) != 1:
            raise EditError(f"{self.path}: '{label}' 起点出现 {self.text.count(start)} 次（应为 1 次）。")
        i = self.text.index(start)
        j = self.text.find(end, i + len(start))
        if j == -1:
            raise EditError(f"{self.path}: '{label}' 找不到终点文本。")
        if include_end:
            j += len(end)
        self.text = self.text[:i] + new + self.text[j:]
        self.log.append(f"  [applied] {label}")

    def changed(self) -> bool:
        return self.text != self.original

    def write(self) -> None:
        out = self.text.replace("\n", "\r\n") if self.crlf else self.text
        data = out.encode("utf-8")
        if self.bom:
            data = b"\xef\xbb\xbf" + data
        self.path.write_bytes(data)


# ---------------------------------------------------------------- architecture-map.md
def edit_architecture_map(doc: Doc) -> None:
    # 1. 第三部分导语：状态说明 + 工作目录说明
    doc.replace_once(
        "map: 第三部分导语",
        "本节只整理 PostgreSQL 部署路径，依据文档、CI 与当前源码，不代表服务已经启动或命令已经验证。",
        "本节只整理 PostgreSQL 部署路径，依据文档、CI 与当前源码；命令的“工作目录”均相对仓库根目录。"
        "Web、Worker 启动，后端 pytest 与前端检查命令已在本机验证通过（见 [docs/vibe-coding-backlog.md](vibe-coding-backlog.md) 的 T-01、T-02、T-29），"
        "浏览器 E2E 与 CI 专用命令未运行。",
    )

    # 2. 第二部分最后一步：两处【待确认】
    doc.replace_once(
        "map: 第二部分 pytest 待确认",
        "按 AGENTS 要求日常跑改动模块的 pytest、合并前跑全量；"
        "【待确认：改动模块／全量 pytest 及岗位浏览器 E2E 的精确命令，AGENTS 只写测试范围，后端 pyproject 没有测试命令入口】，不补造命令。",
        "日常跑改动模块的 pytest（`python -m pytest <路径> -q` 或 `ruoyi dev test <路径> -q`）、合并前跑 CI 常规集合，命令以 "
        "[AGENTS.md「命令」](../AGENTS.md#命令) 为准；"
        "【待确认：岗位浏览器 E2E 的专用命令，见本文「启动命令与定时任务」R4】。",
    )
    doc.replace_once(
        "map: 第二部分前端 lint 待确认",
        "，且现有前端测试脚本不含岗位用例；【待确认：前端 lint 命令，AGENTS 仍为待补且包内无 lint 脚本】。",
        "，包内无 lint 脚本；现有前端测试脚本不含岗位用例。",
    )

    # 3. R3 两处：CLI 过期示例已修正
    doc.replace_once(
        "map: R3 事实描述",
        "唯一单文件原例为 `ruoyi dev test tests/test_log_sanitize_util.py`，而当前文件实际位于",
        "原单文件示例曾写作 `ruoyi dev test tests/test_log_sanitize_util.py`（已修正，backlog T-33），该文件实际位于",
    )
    doc.replace_once(
        "map: R3 待确认处理",
        "修正 CLI 过期示例，并按实际改动确认目录／文件目标；下节保留有效的原文关键字筛选示例，不把自行替换路径后的组合冒充已有原命令。",
        "CLI 过期示例已修正；日常改动范围用 `python -m pytest <路径> -q` 或 `ruoyi dev test <路径> -q`（两种写法均已在本机验证通过），"
        "目录／文件目标按实际改动确定，业务模块没有通用的专用命令表。",
    )

    # 4. 前端脚本整表 -> 精简表
    compact = (
        "**前端包脚本**：完整脚本以各自的 package.json 为准"
        "（[PC](../ruoyi-fastapi-frontend/vue3/web/package.json)、"
        "[移动端](../ruoyi-fastapi-frontend/vue3/mobile/package.json)）；"
        "下表只列检查、测试、构建相关的脚本，各小程序／快应用平台的 dev、build、upload 等脚本不在此列。"
        "调用方式为在对应目录执行 `pnpm run <脚本名>`；表中聚合定义里的 `&&` 由包脚本执行器处理，不要当作 PowerShell 连写命令。\n\n"
        "| 端（工作目录） | 脚本 | 包内原样命令 |\n"
        "|---|---|---|\n"
        "| PC（`ruoyi-fastapi-frontend\\vue3\\web`） | format:check | `prettier --check .` |\n"
        "| PC | test | `pnpm run test:unit && pnpm run test:contract` |\n"
        "| PC | test:unit | `pnpm run test:auth-center && pnpm run test:plugin && pnpm run test:job && pnpm run test:session` |\n"
        "| PC | test:contract | `pnpm run test:time` |\n"
        "| PC | build:prod | `vite build` |\n"
        "| PC | build:docker | `vite build --mode docker` |\n"
        "| 移动端（`ruoyi-fastapi-frontend\\vue3\\mobile`） | format:check | `prettier --check .` |\n"
        "| 移动端 | test | `pnpm run test:unit && pnpm run test:contract` |\n"
        "| 移动端 | test:unit | `node --experimental-vm-modules --test tests/behavior.test.mjs` |\n"
        "| 移动端 | test:contract | `node --test tests/time*.test.js` |\n"
        "| 移动端 | build:h5 | `uni build` |\n"
        "| 移动端 | build:mp-weixin | `uni build -p mp-weixin` |\n\n"
    )
    doc.replace_span(
        "map: 前端脚本整表精简",
        "**PC 的全部包脚本**",
        "**两端格式检查调用**",
        compact,
        include_end=False,
    )

    # 5. PATH 说明指向 playbook
    doc.replace_once(
        "map: 前端 PATH 指引",
        "不凭某个配置依赖推断存在 ESLint／Stylelint 命令。",
        "不凭某个配置依赖推断存在 ESLint／Stylelint 命令。"
        "本机 pnpm／node 不在系统 PATH 时，每个新 PowerShell 先按 [playbook §5.1](playbook.md#51-本机环境与验证清单) 设置 PATH。",
    )

    # 6. sys_job 种子 INSERT 代码块 -> 一句引用
    doc.replace_span(
        "map: sys_job 种子 INSERT 压缩",
        "下面两条是 [ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql]"
        "(../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql#L877-L878)",
        "```\n\n已有库优先通过管理界面配置",
        "原始种子配置见 [ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql]"
        "(../ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql#L875-L880)，字段含义与示例值见上表；"
        "已有库已有这些 ID，不可当作可直接重跑的新增命令，更不能重跑整份初始化 SQL。\n\n已有库优先通过管理界面配置",
        include_end=True,
    )

    # 7. 结尾声明
    doc.replace_once(
        "map: 结尾声明",
        "**命令来自文档与 CI 配置，未实际运行**。",
        "**本节命令来自文档与 CI 配置；已在本机验证的范围见本节开头，浏览器 E2E 与 CI 专用命令未运行。**",
    )

    # 8. 本机绝对路径 -> 相对仓库根目录（最后统一处理）
    before = doc.text
    doc.text = re.sub(r"C:\\Projects\\MDM\\", "", doc.text)
    doc.text = re.sub(r"C:\\Projects\\MDM(?![\\\w])", "仓库根目录", doc.text)
    if "C:\\Projects" in doc.text:
        raise EditError("architecture-map.md 仍有 C:\\Projects 路径残留，请检查。")
    if doc.text != before:
        doc.log.append("  [applied] map: 绝对路径改为相对仓库根目录")
    else:
        doc.log.append("  [skipped: already applied] map: 绝对路径改为相对仓库根目录")


# ---------------------------------------------------------------- playbook.md
PLAYBOOK_SECTION = """### 5.1 本机环境与验证清单

换机器、重装环境或新人上手时按下面检查；工作目录相对仓库根目录，每项都以“能看到什么”为通过标准。

**环境准备（只做一次）**：本机有可用的 PostgreSQL 和 Redis，数据库用 `ruoyi-fastapi-backend/sql/ruoyi-fastapi-pg.sql` 在**空库**上初始化（该脚本含 drop table，不能对已有数据的库重跑）；`ruoyi-fastapi-backend/.env.dev.local` 里放好 `DB_SOURCES`（格式见 `ruoyi-fastapi-backend/docs/local_postgresql.md`，该文件不提交）；在 `ruoyi-fastapi-backend` 下创建并激活虚拟环境，安装 `requirements-pg.txt` 与 `requirements-test.txt`。

**pnpm / node 不在系统 PATH 时**：每个新打开的 PowerShell 先执行一次（关闭终端后需重新设置；pnpm.cmd 创建后一直保留，需要重设的只有 PATH）。下面是作者本机的工具目录，换机器要改成自己的路径：

```powershell
$env:PATH = 'C:\\Projects\\.mdm-tools\\node_modules\\pnpm\\bin;C:\\Projects\\.mdm-tools\\node_modules\\node\\bin;' + $env:PATH
```

| # | 检查项 | 做法 | 通过标准 |
|---|---|---|---|
| 1 | Web 与 Worker 分别启动 | 两个终端，都在 `ruoyi-fastapi-backend` 下激活同一虚拟环境：`ruoyi app run --env=dev`；`ruoyi job worker --env=dev` | 两个进程都不报错退出；Worker 取得租约并完成首次同步后才算就绪，进程存活不等于就绪 |
| 2 | 定时任务链路 | 后台“系统监控 → 定时任务”，对种子任务“系统默认（无参）”点“执行一次”；不要点 `purge_recycle_bin`，它会真实删除文件 | 运行记录变为 success，Worker 终端有任务输出和“执行成功”日志 |
| 3 | 后端测试 | 在 `ruoyi-fastapi-backend` 下：`python -m pytest <测试路径> -q`，或 `ruoyi dev test <测试路径> -q` | 测试通过；合并前再跑 CI 常规集合（命令见 AGENTS.md「命令」） |
| 4 | 前端检查 | 先设置 PATH，再在 `ruoyi-fastapi-frontend/vue3/web`、`vue3/mobile` 下执行 `pnpm run format:check`、`pnpm run test`（PC 另有 `pnpm run build:prod`） | 全部通过；两端都没有 lint 脚本 |
| 5 | 业务任务白名单 | `git grep -n "JOB_WHITE_LIST" -- ruoyi-fastapi-backend` | 定义处为 `JOB_WHITE_LIST = ['module_task']`；业务任务写在 `module_task/` 下即可，无需改底座 |

某项失败时，先分清是环境缺依赖、文档过期还是代码问题，再决定改哪里；值得记录的写进第 10 节。

"""

PLAYBOOK_CHANGELOG = (
    "| 2026-11-29 | 新增 §5.1“本机环境与验证清单”（含本机 pnpm / node 的 PATH 设置）；"
    "起因是首次验证 Web、Worker、pytest 与前端检查时，架构地图里没有对应的验证步骤 |"
)


def edit_playbook(doc: Doc) -> None:
    doc.replace_once(
        "playbook: 新增 §5.1",
        "## 6. 阶段 G：归档与迭代本 playbook",
        PLAYBOOK_SECTION + "## 6. 阶段 G：归档与迭代本 playbook",
    )
    if PLAYBOOK_CHANGELOG in doc.text:
        doc.log.append("  [skipped: already applied] playbook: 变更记录")
    else:
        doc.text = doc.text.rstrip("\n") + "\n" + PLAYBOOK_CHANGELOG + "\n"
        doc.log.append("  [applied] playbook: 变更记录")


# ---------------------------------------------------------------- cli_usage.md
def edit_cli_usage(doc: Doc) -> None:
    old = "tests/test_log_sanitize_util.py"
    new = "tests/utils/test_log_sanitize_util.py"
    n = doc.text.count(old)
    if n == 0:
        if new in doc.text:
            doc.log.append("  [skipped: already applied] cli_usage: pytest 示例路径")
            return
        raise EditError(f"{doc.path}: 找不到 {old}，请检查 §4 的示例是否已被改动。")
    doc.text = doc.text.replace(old, new)
    doc.log.append(f"  [applied] cli_usage: pytest 示例路径（{n} 处）")


TARGETS = [
    ("docs/architecture-map.md", edit_architecture_map),
    ("docs/playbook.md", edit_playbook),
    ("ruoyi-fastapi-backend/docs/cli_usage.md", edit_cli_usage),
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=".", help="仓库根目录，默认当前目录")
    parser.add_argument("--dry-run", action="store_true", help="只检查，不写文件")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    docs: list[Doc] = []
    try:
        for rel, func in TARGETS:
            path = root / rel
            if not path.is_file():
                raise EditError(f"找不到 {path}，请在仓库根目录运行，或用 --root 指定。")
            doc = Doc(path)
            print(rel)
            func(doc)
            for line in doc.log:
                print(line)
            docs.append(doc)
    except EditError as exc:
        print(f"\n[ABORT] {exc}\n未写入任何文件。")
        return 1

    if args.dry_run:
        print("\n[dry-run] 全部检查通过，未写入文件。")
        return 0

    for doc in docs:
        if doc.changed():
            doc.write()
    print("\n完成。请运行 git diff --stat 和 git diff 逐处核对。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
