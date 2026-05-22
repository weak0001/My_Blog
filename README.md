# Flask 个人博客系统

一个基于 Flask 框架构建的个人博客系统，采用工厂模式和蓝图架构设计。

## 功能特性

- ✅ 用户认证（注册、登录、登出）
- ✅ 文章管理（发布、编辑、删除）
- ✅ 分类与标签系统
- ✅ 评论功能
- ✅ 全文搜索
- ✅ 管理后台
- ✅ 响应式设计

## 技术栈

- **框架**: Flask 2.0+
- **ORM**: SQLAlchemy
- **认证**: Flask-Login
- **数据库**: SQLite（开发）/ MySQL（生产）
- **模板**: Jinja2
- **样式**: CSS3

## 项目结构

```
My_Blog/
├── app/                    # 应用模块
│   ├── auth/               # 用户认证蓝图
│   │   ├── __init__.py
│   │   └── routes.py       # 登录/注册/登出/个人资料
│   ├── blog/               # 博客前台蓝图
│   │   ├── __init__.py
│   │   └── routes.py       # 首页/文章/分类/标签/搜索
│   ├── admin/              # 管理后台蓝图
│   │   ├── __init__.py
│   │   └── routes.py       # 文章/分类/评论管理
│   └── main/               # 静态页面蓝图
│       ├── __init__.py
│       └── routes.py       # 关于页面
├── templates/              # Jinja2模板
│   ├── auth/               # 认证页面模板
│   ├── blog/               # 前台页面模板
│   ├── admin/              # 后台页面模板
│   ├── main/               # 静态页面模板
│   └── base.html           # 基础模板
├── static/                 # 静态资源
│   └── css/                # 样式文件
├── config.py               # 配置文件（多环境）
├── factory.py              # 工厂模式创建app
├── extensions.py           # 扩展初始化
├── models.py               # SQLAlchemy模型
└── run.py                  # 入口文件
```

## 安装与运行

### 环境要求

- Python 3.8+
- pip 或 pipenv

### 步骤

1. **克隆项目**

```bash
git clone https://github.com/yourusername/My_Blog.git
cd My_Blog
```

2. **创建虚拟环境**

```bash
# 使用 venv
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

3. **安装依赖**

```bash
pip install flask flask-sqlalchemy flask-login pymysql
```

4. **配置数据库**

开发环境默认使用 SQLite，无需额外配置。

如需使用 MySQL，请修改 `config.py`：

```python
class ProductionConfig(Config):
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://username:password@localhost:3306/my_blog'
```

5. **创建数据库（MySQL）**

```sql
CREATE DATABASE my_blog DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

6. **创建管理员用户**

```python
from factory import create_app
from extensions import db
from models import User

app = create_app()
with app.app_context():
    admin = User(username='admin', email='admin@example.com', is_admin=True)
    admin.set_password('yourpassword')
    db.session.add(admin)
    db.session.commit()
    print('管理员用户创建成功')
```

7. **启动开发服务器**

```bash
python run.py
```

访问 http://localhost:8000 查看网站。

## 路由说明

### 前台路由

| 路由 | 方法 | 功能 |
|------|------|------|
| `/` | GET | 首页（文章列表） |
| `/post/<slug>` | GET | 文章详情 |
| `/category/<slug>` | GET | 分类文章列表 |
| `/tag/<slug>` | GET | 标签文章列表 |
| `/search` | GET | 搜索文章 |
| `/about` | GET | 关于页面 |

### 认证路由

| 路由 | 方法 | 功能 |
|------|------|------|
| `/auth/login` | GET/POST | 用户登录 |
| `/auth/register` | GET/POST | 用户注册 |
| `/auth/logout` | GET | 用户登出 |
| `/auth/profile` | GET/POST | 个人资料 |

### 管理后台路由

| 路由 | 方法 | 功能 |
|------|------|------|
| `/admin/` | GET | 后台首页 |
| `/admin/posts` | GET | 文章列表 |
| `/admin/posts/new` | GET/POST | 新建文章 |
| `/admin/posts/<id>/edit` | GET/POST | 编辑文章 |
| `/admin/posts/<id>/delete` | POST | 删除文章 |
| `/admin/categories` | GET/POST | 分类管理 |
| `/admin/tags` | GET/POST | 标签管理 |
| `/admin/comments` | GET | 评论管理 |

## 配置说明

### 配置文件 (`config.py`)

```python
# 通用配置
class Config:
    SECRET_KEY = 'your-secret-key'          # Session加密密钥
    SQLALCHEMY_TRACK_MODIFICATIONS = False   # 禁用修改跟踪

# 开发环境配置
class DevelopmentConfig(Config):
    DEBUG = False                           # 调试模式
    SQLALCHEMY_DATABASE_URI = 'sqlite:///blog.db'  # SQLite数据库

# 生产环境配置
class ProductionConfig(Config):
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://...'  # MySQL数据库
```

### 环境变量

可以通过环境变量覆盖配置：

- `FLASK_APP`: Flask应用入口
- `FLASK_ENV`: 环境（development/production）
- `DATABASE_URL`: 数据库连接字符串

## 部署建议

### 使用 Gunicorn（生产环境）

```bash
pip install gunicorn
gunicorn -w 4 run:app
```

### 使用 Nginx 反向代理

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /static/ {
        alias /path/to/My_Blog/static/;
        expires 30d;
    }
}
```

## 开发指南

### 添加新功能

1. 在 `app/` 目录下创建新的蓝图模块
2. 在 `models.py` 中定义数据库模型
3. 在 `factory.py` 中注册蓝图
4. 在 `templates/` 中创建模板文件

### 代码规范

- 使用 PEP 8 代码规范
- 使用 Flask 官方推荐的项目结构
- 保持代码简洁和可读性

## 贡献

欢迎提交 Issue 和 Pull Request！

---

**作者**: Mr.He  
**GitHub**: [weak0001](https://github.com/weak0001)