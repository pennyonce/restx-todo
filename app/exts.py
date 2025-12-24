from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
from flask_restx import Api


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention={
        # index:索引
        'ix': 'ix_%(column_0_label)s',
        # unique:唯一约束
        'uq': 'uq_%(table_name)s_%(column_0_name)s',
        # check:检查约束
        'ck': 'ck_%(table_name)s_%(constraint_name)s',
        # foreign key:外键约束
        'fk': 'fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s',
        # primary key:主键约束
        'pk': 'pk_%(table_name)s',
    })
db = SQLAlchemy(model_class=Base)
migrate = Migrate()
jwt = JWTManager()
api = Api(
        title='API 文档',
        version='2.0',
        description='RESTful API - ToDoList',
        doc='/'
)