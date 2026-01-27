#!/bin/bash
set -e

echo "=========================================="
echo "  LovePPT 阿里云部署脚本"
echo "=========================================="

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查是否为 root
if [ "$EUID" -ne 0 ]; then
    echo -e "${RED}请使用 root 用户运行此脚本${NC}"
    exit 1
fi

# 配置变量
APP_DIR="/var/www/loveppt"
APP_USER="www-data"
REPO_URL="https://github.com/yourusername/loveppt.git"  # 修改为你的仓库地址
DOMAIN=""  # 稍后配置

echo -e "${GREEN}[1/7] 更新系统...${NC}"
apt update && apt upgrade -y

echo -e "${GREEN}[2/7] 安装依赖...${NC}"
apt install -y \
    python3.11 \
    python3.11-venv \
    python3.11-dev \
    python3-pip \
    nginx \
    git \
    curl \
    wget \
    vim \
    htop \
    supervisor \
    certbot \
    python3-certbot-nginx

echo -e "${GREEN}[3/7] 创建应用目录...${NC}"
mkdir -p $APP_DIR
mkdir -p $APP_DIR/output
mkdir -p $APP_DIR/logs

echo -e "${GREEN}[4/7] 克隆代码...${NC}"
if [ -d "$APP_DIR/.git" ]; then
    echo "代码已存在，执行 git pull..."
    cd $APP_DIR
    git pull
else
    echo "请输入 Git 仓库地址（留空则手动上传）："
    read -r REPO_URL
    if [ -n "$REPO_URL" ]; then
        git clone $REPO_URL $APP_DIR
    else
        echo -e "${YELLOW}跳过克隆，请手动上传代码到 $APP_DIR${NC}"
    fi
fi

echo -e "${GREEN}[5/7] 设置 Python 虚拟环境...${NC}"
cd $APP_DIR
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn uvicorn[standard]

echo -e "${GREEN}[6/7] 配置环境变量...${NC}"
if [ ! -f "$APP_DIR/.env" ]; then
    cat > $APP_DIR/.env << 'EOF'
# OpenAI API Configuration
OPENAI_API_KEY=your-openai-key
OPENAI_BASE_URL=https://nekoapi.com/v1

# Google API Key
GOOGLE_API_KEY=your-google-key

# Neko API (图片生成)
NEKO_API_KEY=your-neko-key
NEKO_BASE_URL=https://nekoapi.com

# Output directory
OUTPUT_DIR=./output

# JWT Configuration
JWT_SECRET_KEY=change-this-to-a-random-string-in-production

# Payment Configuration
PAYMENT_QR_CODE_URL=/static/payment_qr.jpg
ADMIN_SECRET=change-this-admin-secret
ADMIN_EMAIL=your-admin@email.com
SITE_URL=https://yourdomain.com

# SMTP Email Configuration
SMTP_HOST=smtp.163.com
SMTP_PORT=465
SMTP_USER=your-email@163.com
SMTP_PASSWORD=your-smtp-password
SMTP_FROM=your-email@163.com
SMTP_USE_TLS=true
SMTP_START_TLS=false
EOF
    echo -e "${YELLOW}请编辑 $APP_DIR/.env 配置必要的 API 密钥${NC}"
fi

echo -e "${GREEN}[7/7] 设置权限...${NC}"
chown -R $APP_USER:$APP_USER $APP_DIR
chmod -R 755 $APP_DIR
chmod 600 $APP_DIR/.env

echo ""
echo -e "${GREEN}=========================================="
echo "  基础安装完成！"
echo "==========================================${NC}"
echo ""
echo "接下来请执行以下步骤："
echo ""
echo "1. 编辑环境变量："
echo "   nano $APP_DIR/.env"
echo ""
echo "2. 配置 Nginx（运行 configure-nginx.sh）："
echo "   ./configure-nginx.sh yourdomain.com"
echo ""
echo "3. 安装 systemd 服务："
echo "   cp loveppt.service /etc/systemd/system/"
echo "   systemctl daemon-reload"
echo "   systemctl enable loveppt"
echo "   systemctl start loveppt"
echo ""
echo "4. 配置 SSL 证书："
echo "   certbot --nginx -d yourdomain.com"
echo ""
