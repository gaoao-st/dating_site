# Django交友网站项目部署指南

## 0. 项目打包与代码仓库准备

### 0.1 项目打包前准备
在将项目上传到代码仓库之前，确保完成以下准备工作：

```bash
# 确保在项目根目录下
cd c:\Users\赵锋垚\Desktop\新项目\dating_site

# 创建.gitignore文件(如果不存在)
# 以下是一个基本的.gitignore示例内容
cat > .gitignore << EOF
# Python相关
__pycache__/
*.py[cod]
*$py.class
venv/
.env
.env.example

# Django相关
db.sqlite3
media/
staticfiles/

# 操作系统相关
.DS_Store
Thumbs.db
EOF

# 检查并确保requirements.txt文件包含所有必要依赖
# 可以使用以下命令生成或更新requirements.txt
pip freeze > requirements.txt
```

### 0.2 初始化Git仓库并提交代码
```bash
# 初始化Git仓库
git init

# 添加所有文件到暂存区
git add .

# 提交代码
git commit -m "Initial commit: 交友网站项目"
```

### 0.3 关联远程仓库并推送代码
```bash
# 添加远程仓库(替换为你的仓库URL)
git remote add origin <你的远程仓库URL>

# 推送代码到远程仓库
git push -u origin main
```

## 1. 服务器环境准备

### 1.1 操作系统要求
- 使用 CentOS 7
- 确保服务器已安装 Python 3.8 或更高版本

### 1.2 安装必要系统依赖
```bash
# 更新系统包
sudo yum update -y

# 安装EPEL仓库(提供额外软件包)
sudo yum install -y epel-release

# 安装Python 3.8及相关工具
# 注意：CentOS 7默认提供Python 3.6，如需3.8+需使用SCL或源码编译
# 以下使用SCL安装Python 3.8
sudo yum install -y centos-release-scl
sudo yum install -y rh-python38 rh-python38-python-devel rh-python38-python-pip

echo 'source /opt/rh/rh-python38/enable' >> ~/.bashrc
source ~/.bashrc

# 安装编译工具
sudo yum groupinstall -y 'Development Tools'

# 安装数据库
# 如果继续使用SQLite，无需额外安装
# 如需切换到PostgreSQL，取消下面注释
# sudo yum install -y postgresql-server postgresql-contrib
# sudo postgresql-setup initdb
# sudo systemctl start postgresql
# sudo systemctl enable postgresql

# 安装Nginx
sudo yum install -y nginx

# 安装Git(用于拉取代码)
sudo yum install -y git
```

## 2. 项目部署

### 2.1 克隆项目代码
```bash
# 克隆代码到服务器
git clone <项目仓库URL> /var/www/dating_site
cd /var/www/dating_site
```

### 2.2 创建虚拟环境并安装依赖
```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 安装项目依赖
pip install --upgrade pip
pip install -r requirements.txt
```

### 2.3 配置环境变量
创建.env文件存储敏感信息:
```bash
cp .env.example .env
nano .env
```

在.env文件中添加以下内容:
```
# 数据库配置
# SQLite配置
SQLITE_DB_PATH=/var/www/dating_site/db.sqlite3

# 可选：PostgreSQL配置
# DB_NAME=dating_site
# DB_USER=dating_user
# DB_PASSWORD=your_database_password
# DB_HOST=localhost
# DB_PORT=5432

# Django配置
SECRET_KEY=your_secret_key
DEBUG=False
ALLOWED_HOSTS=your_domain.com,www.your_domain.com

# 静态文件配置
STATIC_ROOT=/var/www/dating_site/staticfiles
MEDIA_ROOT=/var/www/dating_site/media
```

### 2.4 配置Django设置
修改`dating_site/settings.py`文件:
```python
# 添加以下内容
import os
from dotenv import load_dotenv

load_dotenv()

# 更新数据库配置
# 默认使用SQLite
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR, os.environ.get('SQLITE_DB_PATH', 'db.sqlite3')),
    }
}

# 可选：使用PostgreSQL
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.postgresql_psycopg2',
#         'NAME': os.environ.get('DB_NAME'),
#         'USER': os.environ.get('DB_USER'),
#         'PASSWORD': os.environ.get('DB_PASSWORD'),
#         'HOST': os.environ.get('DB_HOST'),
#         'PORT': os.environ.get('DB_PORT'),
#     }
# }

# 静态文件配置
STATIC_URL = 'static/'
STATIC_ROOT = os.environ.get('STATIC_ROOT')
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# 更新DEBUG和ALLOWED_HOSTS
DEBUG = os.environ.get('DEBUG') == 'True'
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS').split(',')
```

### 2.5 数据库迁移
```bash
# 应用数据库迁移
python manage.py migrate

# 创建超级用户(管理员账号)
python manage.py createsuperuser
```

### 2.6 收集静态文件
```bash
python manage.py collectstatic
```

## 3. 配置Gunicorn

### 3.1 安装Gunicorn
```bash
pip install gunicorn
```

### 3.2 创建Gunicorn服务文件
```bash
sudo nano /etc/systemd/system/gunicorn.service
```

添加以下内容:
```ini
[Unit]
Description=gunicorn daemon
After=network.target

[Service]
User=nginx
Group=nginx
WorkingDirectory=/var/www/dating_site
ExecStart=/var/www/dating_site/venv/bin/gunicorn --access-logfile - --workers 3 --bind unix:/var/www/dating_site/dating_site.sock dating_site.wsgi:application

[Install]
WantedBy=multi-user.target
```

### 3.3 启动Gunicorn服务
```bash
sudo systemctl start gunicorn
sudo systemctl enable gunicorn
```

## 4. 配置Nginx

### 4.1 创建Nginx配置文件
```bash
sudo nano /etc/nginx/sites-available/dating_site
```

添加以下内容:
```nginx
server {
    listen 80;
    server_name your_domain.com www.your_domain.com;

    location = /favicon.ico { access_log off; log_not_found off; }
    location /static/ {
        alias /var/www/dating_site/static/;
    }
    location /media/ {
        alias /var/www/dating_site/media/;
    }

    location / {
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_pass http://unix:/var/www/dating_site/dating_site.sock;
    }
}
```

### 4.2 启用Nginx配置
```bash
sudo cp /etc/nginx/sites-available/dating_site /etc/nginx/conf.d/

# 测试Nginx配置
sudo nginx -t

# 启动并启用Nginx
sudo systemctl start nginx
sudo systemctl enable nginx
```

## 5. 配置防火墙
```bash
# 启动防火墙
sudo systemctl start firewalld
sudo systemctl enable firewalld

# 允许Nginx服务
sudo firewall-cmd --permanent --zone=public --add-service=http
sudo firewall-cmd --permanent --zone=public --add-service=https

# 允许SSH服务
sudo firewall-cmd --permanent --zone=public --add-service=ssh

# 重新加载防火墙规则
sudo firewall-cmd --reload
```

## 6. 部署完成后的检查
1. 访问网站首页: http://your_domain.com
2. 访问管理后台: http://your_domain.com/admin
3. 检查网站功能是否正常

## 7. 项目特有工具使用

### 7.1 自定义管理命令
项目包含自定义管理命令，用于更新距离数据：
```bash
# 更新距离数据
python manage.py update_distances
```

### 7.2 测试数据生成
项目提供测试数据生成脚本：
```bash
# 生成测试数据
python create_test_data.py
```

### 7.3 数据检查工具
项目提供数据检查脚本：
```bash
# 检查HomeProfile数据
python check_home_profiles.py
```

## 8. 常见问题解决
- 如果遇到静态文件无法加载，检查STATIC_ROOT配置和Nginx静态文件路径
- 如果数据库连接失败，检查.env文件中的数据库配置是否正确
- 如果网站无法访问，检查Nginx和Gunicorn服务是否正常运行

## 9. 部署更新流程
1. 拉取最新代码: `git pull`
2. 激活虚拟环境: `source venv/bin/activate`
3. 安装新依赖: `pip install -r requirements.txt`
4. 应用数据库迁移: `python manage.py migrate`
5. 收集静态文件: `python manage.py collectstatic`
6. 重启Gunicorn: `sudo systemctl restart gunicorn`
7. 如果修改了Nginx配置，还需重启Nginx: `sudo systemctl restart nginx`

## 10. 部署注意事项
1. **安全考虑**：
   - 确保生产环境中`DEBUG=False`
   - 保管好`SECRET_KEY`和数据库密码等敏感信息
   - 定期备份数据库

2. **性能优化**：
   - 考虑使用Redis缓存静态内容
   - 对于高流量网站，考虑配置负载均衡

3. **监控与维护**：
   - 定期检查服务器日志
   - 设置服务器监控告警
   - 定期更新系统和依赖包