# 网页端部署

网页端沿用当前项目的浏览、搜索、详情、观看历史和播放器代码。电视端继续使用 `index.html`；网页部署入口自动使用电脑布局。网页端不导入电视的初始数据，片源、主题、观看历史和续播进度保存在访问网页的浏览器 `localStorage` 中，不上传到服务器。换浏览器或域名后不会自动带上数据；当前部署版没有网页内的数据迁移功能。

## 服务器要求

- 一台安装 Docker Compose 的 Linux 服务器。
- 一个指向服务器公网地址的域名。
- 公网 80 和 443 端口可访问，用于 Caddy 自动申请 HTTPS 证书。

## 本地预览网页入口

先停止正在使用 8766 端口的 `dev_server.py`，再从项目根目录运行：

```bash
python3 tools/web_server.py
```

打开 `http://127.0.0.1:8766/` 会自动进入网页布局。这个地址的数据与电视应用、其他浏览器以及正式域名彼此隔离。

部署通过 Caddy 提供 HTTPS 和网页访问密码。Caddy Basic Auth 配置需要密码哈希，并应配合 HTTPS 使用，详见 [Caddy 官方说明](https://caddyserver.com/docs/caddyfile/directives/basic_auth)。CMS 跨域请求由同源代理转发，代理不会把请求数据存入数据库。网页配置与观看记录仅存在用户浏览器中。不要把应用服务的 8766 端口直接映射到公网；对外只开放 Caddy 的 80/443 端口。

## 部署

在服务器上克隆项目后进入部署目录：

```bash
git clone https://github.com/onionelle/onion-tv-tizen.git
cd onion-tv-tizen/deploy/web
cp .env.example .env
```

编辑 `.env`，将 `DOMAIN` 改为自己的域名，并设置网页访问用户名。为密码生成 Caddy 哈希：

```bash
docker run --rm caddy:2-alpine caddy hash-password
```

按提示输入密码，把输出的哈希填入 `.env` 的 `WEB_PASSWORD_HASH`。不要把 `.env` 提交到 GitHub。

启动：

```bash
docker compose up -d --build
```

浏览器打开 `https://你的域名/`，输入网页访问用户名和密码即可。查看服务状态：

```bash
docker compose ps
docker compose logs -f caddy app
```

停止服务：

```bash
docker compose down
```

## 数据与限制

- 浏览器数据按浏览器和域名隔离；清除浏览器站点数据会删除片源和观看记录。
- 不使用用户账户或服务端数据库，也不在服务器保存观看记录。
- 首版按桌面浏览器布局部署。网页播放器使用浏览器自身能力；不同浏览器对 HLS、编码格式和跨域媒体的支持不同，电视端 AVPlay 不会在网页中运行。
- 服务器端代理仅供受密码保护的网页使用。请保留 Caddy 密码认证和 HTTPS，不要单独公开代理端口。
- 用户自己添加的片源地址仍需由浏览器或服务器能够访问；若片源需要特殊请求头或浏览器不支持的播放格式，网页播放能力可能受限。

网页部署使用单独的 Docker 构建清单，只复制应用页面和必要脚本，不包含电视初始数据、签名文件或个人开屏背景图。
