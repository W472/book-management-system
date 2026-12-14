# 图书管理系统

前后端分离的图书借阅管理系统：Vue3 前端 + Flask RESTful 后端，覆盖图书、读者、借还、逾期与统计报表。

## 功能

- **图书与读者管理**：书目增删改查、分类与库存维护；读者注册、信息维护、状态管理。
- **借还流程**：借书 / 还书 / 续借，借阅记录可追溯；逾期自动判定并单独列表展示。
- **权限**：基于 JWT 的登录态，管理员与普通读者分权；密码使用 bcrypt 加盐哈希存储。
- **数据看板**：ECharts 展示借阅趋势、分类占比、逾期分布等图表。

## 技术栈

- 后端：Python、Flask、Flask-SQLAlchemy、Flask-JWT-Extended、Flask-Bcrypt、PyMySQL
- 前端：Vue3、Vite、Vue Router、Pinia、Element Plus、ECharts、Axios
- 数据库：MySQL（默认）/ SQLite（开发）

## 目录结构

```
backend/
  app.py            # 应用入口与接口定义
  auth.py           # JWT 签发与校验
  models.py         # User / Book / BorrowRecord 等模型
  config.py         # 配置（数据库地址、密钥，建议用环境变量覆盖）
  requirements.txt
frontend/
  src/
    views/          # Login / Register / Books / Records / Overdue / Users / Charts
    router/         # 路由与守卫
    store/          # Pinia 状态
    api/            # Axios 封装
  package.json
启动前后端bat        # Windows 一键启动脚本
```

## 快速开始

后端：

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py          # 默认 http://127.0.0.1:5000
```

前端：

```bash
cd frontend
npm install
npm run dev            # 默认 http://127.0.0.1:5173
```

Windows 下也可直接双击 `启动前后端bat`。

## 数据库配置

- 默认使用 SQLite（`backend/book_manager.db`），开箱即用。
- 切换到 MySQL：安装 `pymysql`，在 `backend/config.py` 里改用 `mysql+pymysql://<user>:<password>@<host>:3306/book_manager?charset=utf8mb4`，或通过环境变量 `DB_URL` 覆盖；库表由 SQLAlchemy 在首次启动时创建。
- `SECRET_KEY` 与数据库口令请勿写入仓库，建议用环境变量注入。

## 说明

- `backend/book_manager.db`、`node_modules/`、`venv/` 均不纳入版本管理。
- 初始管理员账号在 `backend/app.py` 首次启动时创建，生产环境请立即修改默认口令。
