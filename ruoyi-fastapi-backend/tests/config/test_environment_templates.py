import fnmatch
import json
import runpy
import subprocess
import sys
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
import yaml
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[3]
BACKEND = ROOT / 'ruoyi-fastapi-backend'
ENVIRONMENTS = ('dev', 'prod', 'dockerpg', 'dockermy')
EXPECTED_FIELD_COUNT = 122
EMPTY_SECRETS = (
    'JWT_SECRET_KEY',
    'REDIS_PASSWORD',
    'OIDC_SIGNING_PRIVATE_KEY_PATH',
    'OIDC_SIGNING_KEY_ENCRYPTION_KEY',
    'OIDC_TOKEN_HASH_PEPPER',
    'TRANSPORT_CRYPTO_PRIVATE_KEY',
    'TRANSPORT_CRYPTO_PUBLIC_KEY',
)


def template_values(name: str) -> dict[str, str | None]:
    """只读取明确指定的模板，禁用环境变量插值。"""
    return dict(dotenv_values(BACKEND / f'.env.{name}.example', interpolate=False))


def compose_values(path: Path) -> dict[str, Any]:
    """静态读取 Compose，不加载本机部署配置。"""
    return yaml.safe_load(path.read_text(encoding='utf-8'))


@pytest.mark.parametrize('name', ENVIRONMENTS)
def test_environment_template_fields_and_secrets(name: str) -> None:
    values = template_values(name)
    assert len(values) == EXPECTED_FIELD_COUNT
    assert values.keys() == template_values('dev').keys()
    assert {'APP_ENV', 'DB_DEFAULT_SOURCE', 'DB_SOURCES', 'REDIS_HOST'} <= values.keys()
    for key in EMPTY_SECRETS:
        assert key in values
        assert not values[key], f'{name}: {key} must be empty'
    sources = json.loads(values['DB_SOURCES'])
    assert values['DB_DEFAULT_SOURCE'] in sources
    for source in sources.values():
        assert source['db_password'] == 'REPLACE_WITH_DATABASE_PASSWORD'
    assert values['TRANSPORT_CRYPTO_ENABLED'] == 'true'
    assert values['TRANSPORT_CRYPTO_MODE'] == 'optional'
    assert json.loads(values['TRANSPORT_CRYPTO_LEGACY_KEY_PAIRS']) == []


@pytest.mark.parametrize('name', ENVIRONMENTS)
@pytest.mark.parametrize('example', (False, True))
def test_git_ignores_real_environment_but_not_template(name: str, example: bool) -> None:
    suffix = '.example' if example else ''
    result = subprocess.run(
        ['git', 'check-ignore', '--no-index', '--quiet', '--', f'ruoyi-fastapi-backend/.env.{name}{suffix}'],
        cwd=ROOT,
        capture_output=True,
        check=False,
        timeout=10,
    )
    assert result.returncode == int(example)


@pytest.mark.parametrize('filename', ('.env', *(f'.env.{name}' for name in ENVIRONMENTS), 'signing.pem'))
def test_dockerignore_excludes_environment_and_pem(filename: str) -> None:
    rules = (BACKEND / '.dockerignore').read_text(encoding='utf-8').splitlines()
    ignored = False
    for line in rules:
        rule = line.strip()
        if rule and not rule.startswith('#') and fnmatch.fnmatchcase(filename, rule.lstrip('!')):
            ignored = not rule.startswith('!')
    assert ignored


@pytest.mark.parametrize('engine', ('pg', 'my'))
def test_production_web_and_worker_use_same_environment(engine: str) -> None:
    services = compose_values(ROOT / f'docker-compose.{engine}.yml')['services']
    expected = [f'${{RUOYI_ENV_FILE:-./ruoyi-fastapi-backend/.env.docker{engine}}}']
    for name in (f'ruoyi-backend-{engine}', f'ruoyi-scheduler-{engine}'):
        assert services[name]['env_file'] == expected
        assert 'DB_SOURCES' not in services[name]['environment']
        assert 'JWT_SECRET_KEY' not in services[name]['environment']
    if engine == 'pg':
        assert services['ruoyi-pg']['environment']['POSTGRES_PASSWORD'].startswith('${POSTGRES_PASSWORD:?')


@pytest.mark.parametrize('engine', ('pg', 'my'))
def test_test_compose_uses_isolated_database_and_transport_off(engine: str) -> None:
    path = ROOT / f'ruoyi-fastapi-test/docker-compose.test.{engine}.yml'
    config = compose_values(path)
    services = config['services']
    backend = services[f'ruoyi-backend-{engine}']
    assert backend['env_file'] == [f'../ruoyi-fastapi-backend/.env.docker{engine}.example']
    environment = backend['environment']
    sources = json.loads(environment['DB_SOURCES'])
    expected = json.loads(template_values(f'docker{engine}')['DB_SOURCES'])
    for source in expected.values():
        source['db_password'] = 'root'
    assert sources == expected
    for source in sources.values():
        host = source['db_host']
        database = services[host]
        assert host in backend['depends_on']
        assert source['db_password'] == 'root'
        assert database['environment']['POSTGRES_PASSWORD' if engine == 'pg' else 'MYSQL_ROOT_PASSWORD'] == 'root'
        assert database['container_name'].endswith('-test')
        assert database['networks'] == backend['networks'] == ['ruoyi-network-test']
        production = compose_values(ROOT / f'docker-compose.{engine}.yml')['services'][host]
        assert set(database['ports']).isdisjoint(production['ports'])
    assert config['networks']['ruoyi-network-test']['name'] == 'ruoyi-network-test'
    assert environment['JWT_SECRET_KEY'].startswith('CI-only-')
    assert environment['TRANSPORT_CRYPTO_ENABLED'] == 'false'
    assert environment['TRANSPORT_CRYPTO_MODE'] == 'off'


def test_check_compose_subprocess_uses_templates_not_local_environment(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """执行脚本入口并拦截真实子进程边界，不调用 Docker 或读取真实 env。"""
    monkeypatch.setenv('RUOYI_ENV_FILE', 'must-not-read-deployment-env')
    monkeypatch.setenv('POSTGRES_PASSWORD', 'must-not-use-inherited-password')
    monkeypatch.setattr(sys, 'argv', ['check_compose.py', '--docker', 'mock-docker'])
    calls: list[str] = []

    def fake_run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        compose_file = command[command.index('-f') + 1]
        engine = 'pg' if compose_file.endswith('.pg.yml') else 'my'
        expected = (BACKEND / f'.env.docker{engine}.example').resolve()
        environment = kwargs['env']
        assert Path(environment['RUOYI_ENV_FILE']).is_absolute()
        assert Path(environment['RUOYI_ENV_FILE']) == expected
        assert environment['POSTGRES_PASSWORD'] == 'CI-only-compose-validation-not-a-secret'
        assert environment['FRONTEND_FRAMEWORK'] == 'vue3'
        assert command == [
            'mock-docker',
            'compose',
            '--env-file',
            'ruoyi-fastapi-test/docker.env' if compose_file.startswith('ruoyi-fastapi-test/') else 'docker.env',
            '-f',
            compose_file,
            'config',
            '--format',
            'json',
        ]
        assert kwargs['cwd'] == ROOT
        assert kwargs['capture_output'] is True
        assert kwargs['check'] is True
        frontend = ROOT / 'ruoyi-fastapi-frontend/vue3/web'
        services = {
            'ruoyi-frontend': {
                'build': {'context': str(frontend), 'dockerfile': 'Dockerfile'},
                'volumes': [
                    {
                        'source': str(frontend / f'bin/nginx.docker{engine}.conf'),
                        'target': '/etc/nginx/conf.d/default.conf',
                    }
                ],
            },
            f'ruoyi-backend-{engine}': {'environment': {'RUOYI_PLUGIN_FRONTEND_FRAMEWORK': 'vue3'}},
            f'ruoyi-scheduler-{engine}': {'environment': {'RUOYI_PLUGIN_FRONTEND_FRAMEWORK': 'vue3'}},
        }
        calls.append(compose_file)
        return subprocess.CompletedProcess(command, 0, stdout=json.dumps({'services': services}))

    original_open = Path.open

    def guarded_open(path: Path, *args: Any, **kwargs: Any) -> Any:
        assert not path.name.startswith('.env') or path.name.endswith('.example'), 'Real env access forbidden'
        return original_open(path, *args, **kwargs)

    with patch('subprocess.run', side_effect=fake_run), patch.object(Path, 'open', guarded_open):
        runpy.run_path(str(ROOT / '.github/scripts/check_compose.py'), run_name='__main__')
    assert calls == [
        'docker-compose.my.yml',
        'docker-compose.pg.yml',
        'ruoyi-fastapi-test/docker-compose.test.my.yml',
        'ruoyi-fastapi-test/docker-compose.test.pg.yml',
    ]
    output = capsys.readouterr()
    assert output.out == ''.join(f'vue3: {path} PASS\n' for path in calls)
    assert output.err == ''
