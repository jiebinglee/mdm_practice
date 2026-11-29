"""Ruff 门禁在未激活环境的 Git GUI 下仍使用已安装的项目依赖。"""

import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock

import pytest

ROOT = Path(__file__).resolve().parents[2]
USAGE_EXIT_CODE = 2


@pytest.fixture
def runner() -> ModuleType:
    """独立加载门禁脚本，不导入后端配置或连接服务。"""
    spec = importlib.util.spec_from_file_location('check_ruff', ROOT / '.github/scripts/check_ruff.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_gui_without_activation_uses_project_environment(runner: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv('VIRTUAL_ENV', raising=False)
    monkeypatch.delenv('MDM_HOOK_PYTHON', raising=False)
    monkeypatch.setattr(Path, 'is_file', lambda _path: True)
    probe = Mock(return_value=subprocess.CompletedProcess([], 0))
    monkeypatch.setattr(runner.subprocess, 'run', probe)
    expected = runner.environment_python(ROOT / 'ruoyi-fastapi-backend/.venv-pg313')
    assert runner.find_python() == expected
    assert probe.call_args.args[0][0] == str(expected)


def test_missing_ruff_falls_back_to_current_python(runner: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    # 模拟 CI 系统解释器，与仓库虚拟环境不同，避免测试运行环境被去重。
    monkeypatch.setattr(runner.sys, 'executable', str(ROOT / 'system/python.exe'))
    monkeypatch.delenv('VIRTUAL_ENV', raising=False)
    monkeypatch.delenv('MDM_HOOK_PYTHON', raising=False)
    monkeypatch.setattr(Path, 'is_file', lambda _path: True)
    probe = Mock(side_effect=[subprocess.CompletedProcess([], 1)] * 2 + [subprocess.CompletedProcess([], 0)])
    monkeypatch.setattr(runner.subprocess, 'run', probe)
    assert runner.find_python() == Path(sys.executable)


def test_invalid_explicit_environment_fails_without_fallback(
    runner: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv('MDM_HOOK_PYTHON', str(ROOT / 'missing/python.exe'))
    monkeypatch.setattr(Path, 'is_file', lambda _path: False)
    with pytest.raises(RuntimeError, match='MDM_HOOK_PYTHON'):
        runner.find_python()


@pytest.mark.parametrize('operation', ['check', 'format'])
@pytest.mark.parametrize('exit_code', [0, 1, 2])
def test_preserves_paths_and_failure_codes(
    runner: ModuleType, monkeypatch: pytest.MonkeyPatch, operation: str, exit_code: int
) -> None:
    interpreter = ROOT / 'environment with spaces/python.exe'
    monkeypatch.setattr(runner, 'find_python', lambda: interpreter)
    run = Mock(return_value=subprocess.CompletedProcess([], exit_code))
    monkeypatch.setattr(runner.subprocess, 'run', run)
    assert runner.main([operation, 'file with spaces.py']) == exit_code
    expected = [str(interpreter), '-m', 'ruff', operation]
    if operation == 'format':
        expected.append('--check')
    expected.extend(['--', 'file with spaces.py'])
    run.assert_called_once_with(expected, cwd=ROOT, check=False)


def test_no_environment_returns_failure(runner: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    def missing() -> Path:
        raise RuntimeError('missing Ruff')

    monkeypatch.setattr(runner, 'find_python', missing)
    assert runner.main(['check', 'a.py']) == 1


def test_invalid_operation_is_rejected(runner: ModuleType) -> None:
    assert runner.main(['--fix']) == USAGE_EXIT_CODE
