import os

SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-this-in-production')

MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_USER = 'root'
MYSQL_PASSWORD = '123456'
MYSQL_DATABASE = 'todo_db'

SQLALCHEMY_DATABASE_URI = f'mysql+mysqldb://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}?charset=utf8mb4'

JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'dev-secret-change-in-production'
JWT_ACCESS_TOKEN_EXPIRES = 3600