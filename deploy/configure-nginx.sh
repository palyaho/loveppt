#!/bin/bash
set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# 检查参数
if [ -z "$1" ]; then
    echo -e "${RED}用法: ./configure-nginx.sh yourdomain.com${NC}"
    exit 1
fi

DOMAIN=$1
APP_DIR="/var/www/loveppt"

echo -e "${GREEN}配置 Nginx for $DOMAIN ...${NC}"

# 创建 Nginx 配置
cat > /etc/nginx/sites-available/loveppt << EOF
# LovePPT Nginx Configuration
# Domain: $DOMAIN

upstream loveppt_backend {
    server 127.0.0.1:8000;
    keepalive 32;
}

server {
    listen 80;
    listen [::]:80;
    server_name $DOMAIN www.$DOMAIN;

    # 用于 SSL 证书验证
    location /.well-known/acme-challenge/ {
        root /var/www/html;
    }

    # 重定向到 HTTPS（SSL 配置后启用）
    # return 301 https://\$server_name\$request_uri;

    # 临时 HTTP 配置（SSL 配置后删除以下内容）
    location / {
        proxy_pass http://loveppt_backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 300s;  # 长时间用于图片生成
    }

    # 静态文件
    location /static/ {
        alias $APP_DIR/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # 生成的图片
    location /output/ {
        alias $APP_DIR/output/;
        expires 7d;
        add_header Cache-Control "public";
    }

    # 文件上传大小限制
    client_max_body_size 50M;
}

# HTTPS 配置（certbot 会自动生成）
# server {
#     listen 443 ssl http2;
#     listen [::]:443 ssl http2;
#     server_name $DOMAIN www.$DOMAIN;
#
#     ssl_certificate /etc/letsencrypt/live/$DOMAIN/fullchain.pem;
#     ssl_certificate_key /etc/letsencrypt/live/$DOMAIN/privkey.pem;
#     ssl_session_timeout 1d;
#     ssl_session_cache shared:SSL:50m;
#     ssl_session_tickets off;
#     ssl_protocols TLSv1.2 TLSv1.3;
#     ssl_prefer_server_ciphers off;
#
#     location / {
#         proxy_pass http://loveppt_backend;
#         proxy_http_version 1.1;
#         proxy_set_header Upgrade \$http_upgrade;
#         proxy_set_header Connection "upgrade";
#         proxy_set_header Host \$host;
#         proxy_set_header X-Real-IP \$remote_addr;
#         proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
#         proxy_set_header X-Forwarded-Proto \$scheme;
#         proxy_connect_timeout 60s;
#         proxy_send_timeout 60s;
#         proxy_read_timeout 300s;
#     }
#
#     location /static/ {
#         alias $APP_DIR/static/;
#         expires 30d;
#         add_header Cache-Control "public, immutable";
#     }
#
#     location /output/ {
#         alias $APP_DIR/output/;
#         expires 7d;
#         add_header Cache-Control "public";
#     }
#
#     client_max_body_size 50M;
# }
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
echo -e "${GREEN}Nginx 配置完成！${NC}"
echo ""
echo "下一步：配置 SSL 证书"
echo "  certbot --nginx -d $DOMAIN"
echo ""
