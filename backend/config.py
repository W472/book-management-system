import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # 生产环境请通过环境变量注入真实密钥
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

    # 默认 SQLite，开箱即用
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DB_URL',
        'sqlite:///' + os.path.join(BASE_DIR, 'book_manager.db'),
    )

    # 如需 MySQL，设置环境变量 DB_URL，例如：
    # mysql+pymysql://<user>:<password>@<host>:3306/book_manager?charset=utf8mb4

    SQLALCHEMY_TRACK_MODIFICATIONS = False
