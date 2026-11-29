"""提交时定位已有 Ruff 环境；不安装依赖，不依赖 Git GUI 继承终端的激活状态。"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def environment_python(directory: Path) -> Path:
    """解析 Windows／POSIX 虚拟环境的解释器路径。"""
    return directory / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')


def find_python() -> Path:
    """显式指定优先；否则选择已安装 Ruff 的活动环境、项目环境或当前解释器。"""
    override = os.environ.get('MDM_HOOK_PYTHON')
    if override:
        candidates = [Path(override)]
    else:
        candidates = []
        if os.environ.get('VIRTUAL_ENV'):
            candidates.append(environment_python(Path(os.environ['VIRTUAL_ENV'])))
        candidates.extend(
            environment_python(ROOT / 'ruoyi-fastapi-backend' / name) for name in ('.venv-pg313', '.venv')
        )
        candidates.append(Path(sys.executable))
    for candidate in dict.fromkeys(candidates):
        if not candidate.is_file():
            continue
        result = subprocess.run(
            [
                str(candidate),
                '-c',
                'import importlib.util; import sys; sys.exit(importlib.util.find_spec("ruff") is None)',
            ],
            capture_output=True,
            check=False,
            timeout=15,
        )
        if result.returncode == 0:
            return candidate
    raise RuntimeError('未找到已安装 Ruff 的 Python；请安装项目依赖，或用 MDM_HOOK_PYTHON 指定解释器。')


def main(arguments: list[str]) -> int:
    """仅允许 lint／格式检查，原样保留文件参数和 Ruff 退出码。"""
    if not arguments or arguments[0] not in ('check', 'format'):
        print('用法：check_ruff.py <check|format> <文件...>', file=sys.stderr)
        return 2
    try:
        interpreter = find_python()
        command = [str(interpreter), '-m', 'ruff', arguments[0]]
        if arguments[0] == 'format':
            command.append('--check')
        command.extend(['--', *arguments[1:]])
        return subprocess.run(command, cwd=ROOT, check=False).returncode
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f'Ruff 门禁无法运行：{exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
