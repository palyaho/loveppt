# LovePPT 阿里云部署指南

## 1. 购买阿里云 ECS

1. 登录 [阿里云控制台](https://ecs.console.aliyun.com/)
2. 创建实例：
   - 地域：华东1（杭州）或华东2（上海）
   - 实例规格：ecs.t6-c1m2.large（2核4G）
   - 镜像：Ubuntu 22.04 64位
   - 系统盘：40G SSD
   - 公网带宽：5Mbps（按固定带宽）
   - 安全组：开放 22, 80, 443 端口

3. 记录：
   - 公网IP地址
   - root密码或密钥

## 2. 域名配置

1. 购买域名（阿里云万网）
2. 添加 A 记录指向 ECS 公网IP
3. 备案（国内服务器必须）

## 3. 部署步骤

### 3.1 连接服务器
```bash
ssh root@你的服务器IP
```

### 3.2 上传部署脚本
```bash
# 本地执行，上传脚本到服务器
scp -r deploy/ root@你的服务器IP:/root/
```

### 3.3 执行安装
```bash
# 服务器上执行
cd /root/deploy
chmod +x setup.sh
./setup.sh
```

### 3.4 配置环境变量
```bash
nano /var/www/loveppt/.env
# 修改必要的配置项
```

### 3.5 配置 Nginx SSL
```bash
# 安装 certbot
apt install certbot python3-certbot-nginx -y

# 获取证书（替换为你的域名）
certbot --nginx -d yourdomain.com
```

### 3.6 启动服务
```bash
systemctl start loveppt
systemctl enable loveppt
systemctl restart nginx
```

## 4. 常用命令

```bash
# 查看服务状态
systemctl status loveppt

# 查看日志
journalctl -u loveppt -f

# 重启服务
systemctl restart loveppt

# 更新代码
cd /var/www/loveppt
git pull
systemctl restart loveppt
```

## 5. 目录结构

```
/var/www/loveppt/          # 应用目录
├── venv/                  # Python虚拟环境
├── app/                   # 应用代码
├── static/                # 静态文件
├── output/                # 生成的图片
└── .env                   # 环境配置

/etc/nginx/sites-available/loveppt    # Nginx配置
/etc/systemd/system/loveppt.service   # 服务配置
```
