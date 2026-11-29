#!/usr/bin/env bash
# 本地全量检查（T-20 补充）：GitHub Actions 关闭后，手动替代 Quality 作业并补齐单版本的 Backend／Frontend。
# 用法：bash scripts/check-all.sh        或先 git config alias.ci '!bash scripts/check-all.sh' 再用 git ci
# 说明：只检查不修改；缺 Python／pytest／pnpm／node_modules 时打印提示并跳过，不硬失败。
# 覆盖不到的部分（多版本矩阵、真数据库、浏览器 E2E、Rust 产物）见脚本末尾的说明。
set -u

root=$(git rev-parse --show-toplevel) || exit 1
cd "$root" || exit 1

fail=0

ok()   { printf '   ok   %s\n' "$1"; }
skip() { printf '  skip  %s\n' "$1"; }
bad()  { printf '  FAIL  %s\n' "$1"; fail=1; }

# runq <标签> <工作目录> <命令...>：在指定目录执行并吞掉成功输出，失败时保留最后 15 行。
runq() {
  label=$1
  dir=$2
  shift 2
  if output=$( cd "$dir" && "$@" 2>&1 ); then
    ok "$label"
  else
    bad "$label"
    printf '%s\n' "$output" | tail -n 15 | sed 's/^/          /'
  fi
}

# 优先用后端虚拟环境，和 .githooks/pre-commit 保持一致。
py=''
if [ -x "$root/ruoyi-fastapi-backend/.venv/Scripts/python.exe" ]; then
  py="$root/ruoyi-fastapi-backend/.venv/Scripts/python.exe"
elif [ -x "$root/ruoyi-fastapi-backend/.venv/bin/python" ]; then
  py="$root/ruoyi-fastapi-backend/.venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
  py=python3
elif command -v python >/dev/null 2>&1; then
  py=python
fi

printf '本地全量检查：%s\n' "$root"

printf '\n== 后端静态检查（四目录，同 ci-quality）==\n'
if [ -z "$py" ]; then
  skip '未找到 Python，ruff 与 pytest 全部跳过；先按 docs/playbook.md §5.1 建虚拟环境'
else
  dirs='ruoyi-fastapi-backend ruoyi-fastapi-test .github/scripts .github/tests'
  # ruff 需要在仓库根执行：它按文件路径向上找 ruff.toml，从子目录跑会漏掉 .github 那套配置。
  runq 'ruff check' "$root" "$py" -m ruff check $dirs
  runq 'ruff format --check' "$root" "$py" -m ruff format --check $dirs

  printf '\n== 后端测试 ==\n'
  if "$py" -c 'import pytest' >/dev/null 2>&1; then
    runq 'backend pytest（不含 browser／native／integration）' \
      "$root/ruoyi-fastapi-backend" \
      "$py" -m pytest tests -q --strict-markers -m 'not browser and not native and not integration'
    runq '.github/tests 契约测试' "$root" "$py" -m pytest .github/tests -q
  else
    skip '当前 Python 没有 pytest，跳过后端测试；先安装 requirements-test.txt'
  fi

  printf '\n== 部署配置校验 ==\n'
  # check_compose.py 内部调用 docker compose config，没有 Docker 只能跳过。
  if ! command -v docker >/dev/null 2>&1; then
    skip '未找到 docker，跳过 Compose 校验'
  elif [ ! -f "$root/.github/scripts/check_compose.py" ]; then
    skip '未找到 .github/scripts/check_compose.py'
  else
    runq 'Compose 配置校验' "$root" "$py" .github/scripts/check_compose.py
  fi
fi

printf '\n== 前端格式与时间契约 ==\n'
if ! command -v pnpm >/dev/null 2>&1; then
  skip '未找到 pnpm，跳过前端检查；PATH 设置见 docs/playbook.md §5.1'
else
  for pkg in web mobile; do
    dir="ruoyi-fastapi-frontend/vue3/$pkg"
    if [ ! -d "$dir/node_modules" ]; then
      skip "$pkg 未安装依赖（先在该目录 pnpm install）"
      continue
    fi
    runq "$pkg 格式检查" "$root/$dir" pnpm run format:check
    # 时区契约要和 ci-frontend 一致：三个时区各起一次，进程内 TZ 决定本地时间解析。
    for zone in UTC Asia/Shanghai America/New_York; do
      runq "$pkg 时间契约 $zone" "$root/$dir" env TZ="$zone" pnpm run test:contract
    done
  done
fi

printf '\n== 汇总 ==\n'
if [ "$fail" -eq 0 ]; then
  printf '  全部通过。\n'
else
  printf '  有失败项，见上面的 FAIL 行；对应修复命令在每段提示里。\n'
fi

cat <<'NOTE'

说明：本脚本等价于 CI 的 Quality 作业，加上单版本单平台的 Backend／Frontend。
以下部分本地替代不了，需要时临时开 GitHub Actions 或手工准备环境：
  - Backend 的 Python 3.10–3.14 五版矩阵、Windows runner 差异
  - Frontend 的 Node 22/24 双版本、Docker 构建、Chromium 冒烟、微信端构建
  - Integration：真 MySQL／PostgreSQL／Redis 与插件发布产物
  - E2E：docker compose 起整套服务后跑浏览器全流程
  - Native：Ubuntu + Windows 双系统构建签名插件产物
NOTE

exit $fail
