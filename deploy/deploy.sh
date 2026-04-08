#!/bin/bash
# 部署脚本 - 一键部署前后端

# 1. 构建前端
echo "📦 构建前端..."
cd "$(dirname "$0")/.."
npm run build

# 2. 创建部署目录
DEPLOY_DIR="/var/www/blog"
sudo mkdir -p $DEPLOY_DIR

# 3. 复制文件
echo "📁 复制文件..."
sudo cp -r dist/* $DEPLOY_DIR/
sudo cp backend_api.py $DEPLOY_DIR/

# 4. 安装依赖
echo "📦 安装后端依赖..."
cd $DEPLOY_DIR
sudo pip install flask flask-cors gunicorn

# 5. 启动后端
echo "🚀 启动后端服务..."
sudo cp deploy/blog-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable blog-api
sudo systemctl start blog-api

echo "✅ 部署完成！"
echo "   前端: http://your-server-ip"
echo "   后端: http://your-server-ip/api/"