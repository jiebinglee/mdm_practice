# RuoYi-FastAPI Windows Server 生产发布完整文档

## 1. 适用范围

本文档适用于：

- Windows Server 云服务器
- Nginx 反向代理
- HTTP 生产访问，不使用 HTTPS
- 不使用 IIS
- 前后端分离部署
- 源码目录和生产目录分离
- 生产环境使用 `prod`

本方案是根据当前仓库中的配置整理而成，核心依据来自：

- [README.md](../README.md)
- [ruoyi-fastapi-backend/.env.prod](../ruoyi-fastapi-backend/.env.prod)
- [ruoyi-fastapi-frontend/vue3/web/.env.production](../ruoyi-fastapi-frontend/vue3/web/.env.production)
- [ruoyi-fastapi-backend/docs/scheduler_worker.md](../ruoyi-fastapi-backend/docs/scheduler_worker.md)
- [ruoyi-fastapi-frontend/vue3/web/bin/nginx.dockerpg.conf](../ruoyi-fastapi-frontend/vue3/web/bin/nginx.dockerpg.conf)

---

## 2. 设计目标

1. 生产环境域名访问稳定
2. 前端和后端彼此分离部署
3. 源码目录与运行目录分离
4. Nginx 作为入口和反向代理
5. 不依赖 IIS
6. 不要求 HTTPS
7. 后端 Web 和 Worker 分开运行
8. 适用于云服务器的 Windows 环境

---

## 3. 生产架构建议

### 3.1 推荐目录结构

```text
C:\Deploy\
├── ruoyi-frontend\
│   └── dist\
├── ruoyi-backend\
│   ├── .venv\
│   ├── .env.prod\
│   ├── logs\
│   └── ...
├── ruoyi-worker\
│   ├── .venv\
│   ├── logs\
│   └── ...
├── nginx\
│   └── conf\
└── logs\
```

### 3.2 源码目录

源码保留在：

```text
C:\Projects\MDM\
```

不要将源码目录直接作为正式生产目录使用。

---

## 4. 关键配置约定

### 4.1 后端生产环境

后端默认生产配置文件：

- [ruoyi-fastapi-backend/.env.prod](../ruoyi-fastapi-backend/.env.prod)

关键配置：

```dotenv
APP_ENV = 'prod'
APP_ROOT_PATH = '/prod-api'
APP_HOST = '0.0.0.0'
APP_PORT = 9099
```

含义：

- 后端运行在生产环境
- API 前缀为 `/prod-api`
- 监听本机所有地址，端口为 9099

### 4.2 前端生产环境

前端默认生产配置：

- [ruoyi-fastapi-frontend/vue3/web/.env.production](../ruoyi-fastapi-frontend/vue3/web/.env.production)

关键配置：

```dotenv
VITE_APP_ENV = 'production'
VITE_APP_BASE_API = '/prod-api'
VITE_APP_PLUGIN_BASE = '/prod-api'
```

含义：

- 前端生产环境访问后端时统一使用 `/prod-api`
- 前端和后端前缀必须保持一致

---

## 5. 为什么必须区分源码目录和部署目录

这是一个典型的前后端分离项目，源码和部署产物的职责不同：

- 源码目录：用于代码维护、调试、版本管理、更新
- 部署目录：用于实际运行，通常是纯产物与运行环境

这样做的好处：

- 避免源码被前端构建垃圾或后端运行日志污染
- 方便回滚和灰度发布
- 便于维护生产环境
- 减少误操作对开发代码造成破坏

---

## 6. 先决条件

### 6.1 服务器环境

在 Windows Server 上需要准备：

- Git
- Python 3.13 / 3.12（推荐 3.13）
- Node.js 22+
- pnpm
- Nginx
- 可选：NSSM
- 域名解析已绑定到服务器公网 IP

### 6.2 域名和端口说明

建议使用：

```text
http://admin.example.com
```

访问规则：

- `http://admin.example.com`：前端页面
- `http://admin.example.com/prod-api`：后端 API
- `http://admin.example.com/prod-api/...`：后端接口路径

---

## 7. 部署步骤

## 7.1 拉取源码

```powershell
cd C:\Deploy
git clone <你的仓库地址>
```

推荐目录：

```text
C:\Deploy\RuoYi-FastAPI
```

---

## 7.2 后端环境准备

进入后端目录：

```powershell
cd C:\Deploy\RuoYi-FastAPI\ruoyi-fastapi-backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

根据数据库类型安装依赖：

### MySQL

```powershell
python -m pip install -r requirements.txt
```

### PostgreSQL

```powershell
python -m pip install -r requirements-pg.txt
```

> 如果服务器是全新环境，后端也必须先安装依赖；不能只安装前端。后端依赖必须在虚拟环境中安装。

---

## 7.3 前端构建准备

进入前端目录：

```powershell
cd C:\Deploy\RuoYi-FastAPI\ruoyi-fastapi-frontend\vue3\web
npm install -g pnpm@11.28.6
pnpm install
pnpm run build:prod
```

构建完成后，默认输出目录通常为：

```text
C:\Deploy\RuoYi-FastAPI\ruoyi-fastapi-frontend\vue3\web\dist
```

将产物复制到独立部署目录：

```powershell
New-Item -ItemType Directory -Force -Path C:\Deploy\ruoyi-frontend | Out-Null
Copy-Item "C:\Deploy\RuoYi-FastAPI\ruoyi-fastapi-frontend\vue3\web\dist\*" "C:\Deploy\ruoyi-frontend\" -Recurse -Force
```

这样前端源码和生产目录被分离了。

---

## 7.4 后端独立部署目录

建议把后端运行目录复制到一个独立目录：

```powershell
New-Item -ItemType Directory -Force -Path C:\Deploy\ruoyi-backend | Out-Null
Copy-Item "C:\Deploy\RuoYi-FastAPI\ruoyi-fastapi-backend\*" "C:\Deploy\ruoyi-backend\" -Recurse -Force
```

建议把虚拟环境也放在部署目录：

```powershell
cd C:\Deploy\ruoyi-backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

> 只要不是源码环境，生产环境都应脱离源码目录。

---

## 7.5 配置生产环境文件

在部署目录中使用生产配置：

```text
C:\Deploy\ruoyi-backend\.env.prod
```

示例：

```dotenv
APP_ENV = 'prod'
APP_ROOT_PATH = '/prod-api'
APP_HOST = '0.0.0.0'
APP_PORT = 9099
DB_SOURCES = '{ ... }'
REDIS_HOST = '127.0.0.1'
```

前端可在部署目录中保留：

```text
C:\Deploy\ruoyi-frontend\.env.production
```

或直接在构建时统一写好环境变量。

---

## 8. 后端启动

### 8.1 启动 Web

```powershell
cd C:\Deploy\ruoyi-backend
.\.venv\Scripts\Activate.ps1
ruoyi app run --env=prod
```

### 8.2 启动 Worker

该项目要求调度 Worker 必须单独启动：

```powershell
cd C:\Deploy\ruoyi-backend
.\.venv\Scripts\Activate.ps1
ruoyi job worker --env=prod
```

> 注意：Web 和 Worker 是两个进程，不应混在同一命令里。

---

## 9. Nginx 生产配置模板

Nginx 推荐部署在 Windows Server 上并监听 80 端口，示例：

```nginx
worker_processes 1;

events {
    worker_connections 1024;
}

http {
    include       mime.types;
    default_type  application/octet-stream;
    sendfile        on;
    keepalive_timeout  65;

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
        }
    }
}
```

### 9.1 访问规则

- `http://admin.example.com` → 前端页面
- `http://admin.example.com/prod-api/auth/status` → 后端状态接口
- `http://admin.example.com/prod-api/...` → 后端 API

---

## 10. 使用 NSSM 注册 Windows 服务（推荐）

NSSM 不是必须，但强烈建议用于正式生产环境。

### 10.1 安装 NSSM

```powershell
winget install -e --id NSSM.NSSM
```

### 10.2 注册后端 Web 服务

```powershell
nssm install ruoyi-backend "C:\Deploy\ruoyi-backend\.venv\Scripts\python.exe"
nssm set ruoyi-backend AppDirectory "C:\Deploy\ruoyi-backend"
nssm set ruoyi-backend AppParameters "-m cli.main app run --env=prod"
nssm start ruoyi-backend
```

### 10.3 注册 Worker 服务

```powershell
nssm install ruoyi-worker "C:\Deploy\ruoyi-backend\.venv\Scripts\python.exe"
nssm set ruoyi-worker AppDirectory "C:\Deploy\ruoyi-backend"
nssm set ruoyi-worker AppParameters "-m cli.main job worker --env=prod"
nssm start ruoyi-worker
```

### 10.4 查看服务状态

```powershell
nssm status ruoyi-backend
nssm status ruoyi-worker
```

---

## 11. 验证步骤

### 11.1 检查前端是否可访问

浏览器访问：

```text
http://admin.example.com
```

若页面正常返回，则前端静态站点可用。

### 11.2 检查后端接口

在浏览器中或 PowerShell 中测试：

```powershell
Invoke-WebRequest "http://admin.example.com/prod-api/auth/status"
```

如果返回正常的 JSON 或状态响应，说明后端已暴露成功。

### 11.3 检查 Worker 是否正常运行

```powershell
Get-Process | Where-Object { $_.ProcessName -match "python" }
```

也可以检查日志输出与后端状态。

### 11.4 检查端口

```powershell
netstat -ano | findstr :80
netstat -ano | findstr :9099
```

---

## 12. OIDC 与 HTTPS 说明

如果你启用了统一认证中心 OIDC，则项目文档要求：

- 生产环境必须使用 HTTPS
- `OIDC_ISSUER` 必须是公开 HTTPS 地址
- `OIDC_PUBLIC_BASE_URL` 必须与 `OIDC_ISSUER` 一致
- Issuer 不能带路径前缀

参考文档：

- [ruoyi-fastapi-backend/docs/unified_authentication_developer_guide.md](../ruoyi-fastapi-backend/docs/unified_authentication_developer_guide.md)

本次简化部署方案默认不启用 HTTPS，因此不采用 OIDC 生产配置。

---

## 13. 常见问题排查

### 13.1 端口占用

```powershell
netstat -ano | findstr :80
netstat -ano | findstr :9099
```

如果端口被占用：

- 停止冲突服务
- 或修改 Nginx 和后端端口

### 13.2 前端白屏

可能原因：

- `dist` 目录不存在
- Nginx root 路径错误
- 前端构建失败

排查方式：

```powershell
Get-ChildItem C:\Deploy\ruoyi-frontend
```

### 13.3 API 404

可能原因：

- 后端未启动
- `/prod-api` 配置不一致
- `APP_ROOT_PATH` 与前端 `VITE_APP_BASE_API` 不一致

检查：

- 后端 `.env.prod` 中 `APP_ROOT_PATH`
- 前端 `.env.production` 中 `VITE_APP_BASE_API`

### 13.4 Worker 不执行任务

检查：

- Worker 进程是否正常启动
- Redis 和数据库是否可用
- 任务配置和表结构是否已创建

---

## 14. 部署完成后的标准说明

标准的发布结果为：

- 服务器上有独立源码目录
- 服务器上有独立生产目录
- Nginx 监听域名和 80 端口
- 前端目录由 Nginx 托管
- 后端运行在 9099
- Worker 单独运行
- 前端访问入口：`http://admin.example.com`
- 后端访问入口：`http://admin.example.com/prod-api`

---

## 15. 最终结论

对于 Windows Server 云服务器下的生产部署，最稳妥且符合当前项目设计的方式是：

- 使用 Nginx 作为外部入口
- 使用 HTTP + 域名，不使用 HTTPS
- 使用单独的部署目录，不和源码目录混装
- 后端 Web 与 Worker 分开启动
- 前端构建产物和后端运行目录分离
- 如需长期稳定运行，建议使用 NSSM 托管 Python 服务

该方案既符合仓库当前配置，也满足“源码和生产文件分离”的部署要求。
