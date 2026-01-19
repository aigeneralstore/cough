# 部署指南

本文档提供多种部署方式。

---

## 📦 方式 1: 本地部署（推荐用于开发）

### 前置要求
- Python 3.8+
- FFmpeg

### 步骤

1. **克隆项目**
   ```bash
   git clone <your-repo-url>
   cd cough
   ```

2. **运行启动脚本**
   ```bash
   chmod +x start.sh
   ./start.sh
   ```

   启动脚本会自动：
   - 检查依赖
   - 创建虚拟环境
   - 安装 Python 包
   - 启动应用

3. **访问应用**

   打开浏览器访问 http://localhost:5000

---

## 🐳 方式 2: Docker 部署

### 前置要求
- Docker
- Docker Compose

### 步骤

1. **克隆项目**
   ```bash
   git clone <your-repo-url>
   cd cough
   ```

2. **配置环境变量**
   ```bash
   cp .env.example .env
   # 编辑 .env 添加 ANTHROPIC_API_KEY
   ```

3. **构建并运行**
   ```bash
   docker-compose up -d
   ```

4. **查看日志**
   ```bash
   docker-compose logs -f
   ```

5. **停止服务**
   ```bash
   docker-compose down
   ```

---

## ☁️ 方式 3: 云服务器部署

### 在 Ubuntu/Debian 服务器上部署

1. **连接服务器**
   ```bash
   ssh user@your-server-ip
   ```

2. **更新系统**
   ```bash
   sudo apt-get update
   sudo apt-get upgrade -y
   ```

3. **安装依赖**
   ```bash
   # Python 3
   sudo apt-get install -y python3 python3-pip python3-venv

   # FFmpeg
   sudo apt-get install -y ffmpeg

   # Nginx (可选)
   sudo apt-get install -y nginx
   ```

4. **克隆项目**
   ```bash
   cd /var/www
   sudo git clone <your-repo-url> cough
   cd cough
   ```

5. **配置应用**
   ```bash
   cp .env.example .env
   sudo nano .env  # 添加 API 密钥
   ```

6. **安装 Python 依赖**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

7. **使用 Gunicorn 运行**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

8. **配置 Systemd 服务**

   创建服务文件：
   ```bash
   sudo nano /etc/systemd/system/cough-analyzer.service
   ```

   内容：
   ```ini
   [Unit]
   Description=Cough Analysis System
   After=network.target

   [Service]
   User=www-data
   Group=www-data
   WorkingDirectory=/var/www/cough
   Environment="PATH=/var/www/cough/venv/bin"
   ExecStart=/var/www/cough/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 app:app

   [Install]
   WantedBy=multi-user.target
   ```

9. **启动服务**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl start cough-analyzer
   sudo systemctl enable cough-analyzer
   sudo systemctl status cough-analyzer
   ```

10. **配置 Nginx 反向代理**

    创建 Nginx 配置：
    ```bash
    sudo nano /etc/nginx/sites-available/cough-analyzer
    ```

    内容：
    ```nginx
    server {
        listen 80;
        server_name your-domain.com;

        client_max_body_size 100M;

        location / {
            proxy_pass http://127.0.0.1:5000;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;

            # 超时设置
            proxy_connect_timeout 300;
            proxy_send_timeout 300;
            proxy_read_timeout 300;
        }
    }
    ```

11. **启用站点**
    ```bash
    sudo ln -s /etc/nginx/sites-available/cough-analyzer /etc/nginx/sites-enabled/
    sudo nginx -t
    sudo systemctl restart nginx
    ```

12. **配置 SSL（推荐）**
    ```bash
    sudo apt-get install -y certbot python3-certbot-nginx
    sudo certbot --nginx -d your-domain.com
    ```

---

## 🔐 安全建议

1. **保护 API 密钥**
   - 不要将 `.env` 文件提交到 Git
   - 使用环境变量或密钥管理服务

2. **防火墙配置**
   ```bash
   sudo ufw allow 22    # SSH
   sudo ufw allow 80    # HTTP
   sudo ufw allow 443   # HTTPS
   sudo ufw enable
   ```

3. **定期更新**
   ```bash
   sudo apt-get update
   sudo apt-get upgrade
   ```

4. **监控日志**
   ```bash
   sudo journalctl -u cough-analyzer -f
   ```

5. **限制上传大小**

   在 `.env` 中设置：
   ```env
   MAX_VIDEO_SIZE_MB=50
   ```

6. **设置速率限制**

   可以使用 Nginx 限制请求频率：
   ```nginx
   limit_req_zone $binary_remote_addr zone=cough:10m rate=10r/m;

   location /api/ {
       limit_req zone=cough burst=5;
       # ... 其他配置
   }
   ```

---

## 📊 性能优化

1. **使用 Gunicorn 多进程**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

   Worker 数量建议：`2 × CPU核心数 + 1`

2. **配置缓存**

   Nginx 静态文件缓存：
   ```nginx
   location /static/ {
       expires 1d;
       add_header Cache-Control "public, immutable";
   }
   ```

3. **定期清理上传文件**

   添加 cron 任务：
   ```bash
   # 每小时清理超过1小时的文件
   0 * * * * find /var/www/cough/uploads -type f -mmin +60 -delete
   ```

---

## 🐛 故障排除

### 服务无法启动

检查日志：
```bash
sudo journalctl -u cough-analyzer -n 50
```

### FFmpeg 错误

确认安装：
```bash
ffmpeg -version
which ffmpeg
```

### API 连接错误

检查 API 密钥：
```bash
cat .env | grep ANTHROPIC_API_KEY
```

测试 API：
```bash
curl https://api.anthropic.com/v1/messages \
  -H "x-api-key: YOUR_KEY" \
  -H "anthropic-version: 2023-06-01"
```

### Nginx 502 错误

检查后端服务：
```bash
sudo systemctl status cough-analyzer
curl http://127.0.0.1:5000/api/health
```

---

## 📈 监控和维护

### 健康检查

添加监控脚本：
```bash
#!/bin/bash
response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5000/api/health)
if [ $response != "200" ]; then
    echo "Service is down!"
    sudo systemctl restart cough-analyzer
fi
```

### 日志轮转

配置 logrotate：
```bash
sudo nano /etc/logrotate.d/cough-analyzer
```

内容：
```
/var/log/cough-analyzer/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
}
```

---

## 🌐 域名配置

1. 购买域名
2. 配置 DNS A 记录指向服务器 IP
3. 使用 Certbot 配置 SSL
4. 更新 Nginx 配置

---

## 📞 需要帮助？

- 查看 [README.md](README.md) 获取更多信息
- 提交 Issue 报告问题
- 查看日志文件诊断问题

---

**祝部署顺利！** 🚀
