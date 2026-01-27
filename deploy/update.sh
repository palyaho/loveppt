#!/bin/bash
set -e

# LovePPT 快速更新脚本
# 用法: ./update.sh

APP_DIR="/var/www/loveppt"

echo "=========================================="
echo "  LovePPT 更新脚本"
echo "=========================================="

cd $APP_DIR

echo "[1/4] 拉取最新代码..."
git pull

echo "[2/4] 更新依赖..."
source venv/bin/activate
pip install -r requirements.txt --quiet

echo "[3/4] 重启服务..."
systemctl restart loveppt

echo "[4/4] 检查状态..."
sleep 2
systemctl status loveppt --no-pager

echo ""
echo "更新完成！"
