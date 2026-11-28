param(
    [string]$RepoRoot = "C:\\Deploy\\RuoYi-FastAPI",
    [string]$BackendRoot = "C:\\Deploy\\ruoyi-backend",
    [string]$FrontendRoot = "C:\\Deploy\\ruoyi-frontend",
    [string]$NginxConfPath = "C:\\nginx\\conf\\nginx.conf",
    [string]$NginxExe = "C:\\nginx\\nginx.exe",
    [switch]$SkipInstallDeps,
    [switch]$SkipNginxConfig,
    [switch]$SkipNssmCheck
)

$ErrorActionPreference = "Stop"

function Write-Info($msg) {
    Write-Host "[INFO] $msg" -ForegroundColor Cyan
}

function Write-Warn($msg) {
    Write-Host "[WARN] $msg" -ForegroundColor Yellow
}

function Ensure-Dir([string]$path) {
    if (-not (Test-Path -Path $path)) {
        New-Item -ItemType Directory -Path $path -Force | Out-Null
    }
}

function Ensure-Command([string]$commandName) {
    $cmd = Get-Command $commandName -ErrorAction SilentlyContinue
    if (-not $cmd) {
        throw "命令未找到: $commandName。请先安装对应软件。"
    }
}

function Install-PythonDeps([string]$backendDir) {
    if ($SkipInstallDeps) {
        Write-Warn "跳过 Python 依赖安装。"
        return
    }

    if (-not (Test-Path (Join-Path $backendDir ".venv"))) {
        Write-Info "创建 Python 虚拟环境..."
        & python -m venv (Join-Path $backendDir ".venv")
    }

    $venvPython = Join-Path $backendDir ".venv\Scripts\python.exe"
    if (-not (Test-Path $venvPython)) {
        throw "未找到虚拟环境 Python: $venvPython"
    }

    Write-Info "安装后端 Python 依赖..."
    & $venvPython -m pip install --upgrade pip
    & $venvPython -m pip install -r (Join-Path $backendDir "requirements.txt")
}

function Ensure-NginxConfig() {
    if ($SkipNginxConfig) {
        Write-Warn "跳过 Nginx 配置生成。"
        return
    }

    Ensure-Dir (Split-Path $NginxConfPath -Parent)

    $configText = @'
worker_processes 1;

events {
    worker_connections 1024;
}

http {
    include       mime.types;
    default_type  application/octet-stream;
    sendfile        on;
    keepalive_timeout  65;

    access_log C:/nginx/logs/access.log;
    error_log C:/nginx/logs/error.log warn;

    proxy_connect_timeout 30s;
    proxy_read_timeout 300s;
    proxy_send_timeout 300s;

    server {
        listen 80;
        server_name admin.example.com;

        root C:/Deploy/ruoyi-frontend;
        index index.html;

        location / {
            try_files $uri $uri/ /index.html;
        }

        location /prod-api/ {
            proxy_pass http://127.0.0.1:9099/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_set_header X-Forwarded-Host $host;
            proxy_set_header X-Forwarded-Port 80;
        }

        error_page 500 502 503 504 /50x.html;
        location = /50x.html {
            root C:/Deploy/ruoyi-frontend;
        }
    }
}
'@

    Set-Content -Path $NginxConfPath -Value $configText -Encoding UTF8
    Write-Info "已写入 Nginx 配置: $NginxConfPath"
}

function Ensure-Nssm() {
    if ($SkipNssmCheck) {
        Write-Warn "跳过 NSSM 检查。"
        return
    }

    $nssm = Get-Command nssm -ErrorAction SilentlyContinue
    if (-not $nssm) {
        throw "NSSM 未安装，请先执行: winget install -e --id NSSM.NSSM"
    }
}

function Register-Service([string]$serviceName, [string]$pythonExe, [string]$appDirectory, [string]$appParameters) {
    Write-Info "注册服务: $serviceName"
    & nssm install $serviceName $pythonExe
    & nssm set $serviceName AppDirectory $appDirectory
    & nssm set $serviceName AppParameters $appParameters
    & nssm set $serviceName Start SERVICE_AUTO_START
    & nssm set $serviceName DisplayName $serviceName
    & nssm set $serviceName Description "RuoYi-FastAPI $serviceName"
    & nssm start $serviceName
}

# 1. 基础检查
Ensure-Command python
Ensure-Command git

# 2. 目录准备
Ensure-Dir $BackendRoot
Ensure-Dir $FrontendRoot

if (-not (Test-Path $RepoRoot)) {
    throw "源码目录不存在: $RepoRoot。请先 git clone 仓库到该目录。"
}

# 3. 后端依赖安装
Install-PythonDeps $BackendRoot

# 4. Nginx 配置
if (Test-Path $NginxExe) {
    Ensure-NginxConfig
}
else {
    Write-Warn "未检测到安装的 Nginx ($NginxExe)，跳过配置生成。请手动配置 Nginx。"
}

# 5. NSSM 检查
Ensure-Nssm

# 6. 注册服务
$backendPython = Join-Path $BackendRoot ".venv\Scripts\python.exe"
Register-Service "ruoyi-backend" $backendPython $BackendRoot "-m cli.main app run --env=prod"

$workerPython = Join-Path $BackendRoot ".venv\Scripts\python.exe"
Register-Service "ruoyi-worker" $workerPython $BackendRoot "-m cli.main job worker --env=prod"

Write-Info "完成。生产环境服务已注册并启动。"
Write-Info "访问地址： http://admin.example.com"
Write-Info "API 前缀： /prod-api"
Write-Host "" 
Write-Host "后续检查命令：" -ForegroundColor Green
Write-Host "  nssm status ruoyi-backend" -ForegroundColor Green
Write-Host "  nssm status ruoyi-worker" -ForegroundColor Green
Write-Host "  Invoke-WebRequest http://admin.example.com/prod-api/auth/status" -ForegroundColor Green
