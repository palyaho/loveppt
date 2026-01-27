#!/bin/bash
set -e

# LovePPT Nginx 配置（IP直接访问，无域名）
# 用法: ./configure-nginx-ip.sh

APP_DIR="/var/www/loveppt"

echo "配置 Nginx (IP直接访问)..."

# 创建 Nginx 配置
cat > /etc/nginx/sites-available/loveppt << 'EOF'
# LovePPT Nginx Configuration (IP Access)

upstream loveppt_backend {
    server 127.0.0.1:8000;
    keepalive 32;
}

server {
    listen 80 default_server;
    listen [::]:80 default_server;

    location / {
        proxy_pass http://loveppt_backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 300s;
    }

    # 静态文件
    location /static/ {
        alias /var/www/loveppt/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # 生成的图片
    location /output/ {
        alias /var/www/loveppt/output/;
        expires 7d;
        add_header Cache-Control "public";
    }

    # 文件上传大小限制
    client_max_body_size 50M;
}
EOF

# 启用站点
ln -sf /etc/nginx/sites-available/loveppt /etc/nginx/sites-enabled/

# 删除默认站点
rm -f /etc/nginx/sites-enabled/default

# 测试配置
nginx -t

# 重载 Nginx
systemctl reload nginx

echo ""
echo "Nginx 配置完成！"
echo "访问地址: http://115.191.33.135"
echo ""
