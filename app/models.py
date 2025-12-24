from datetime import datetime

from sqlalchemy.orm import Mapped, mapped_column
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import Integer, String, Text, Float, DateTime, ForeignKey

from .exts import db
from enum import Enum as PyEnum
from sqlalchemy import Enum as SQLEnum

class User(db.Model):
    __tablename__ = 'user'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100), unique=True)
    _password: Mapped[str] = mapped_column(String(500))

    def __init__(self, *args, **kw):
        password = kw.get('password')
        if password:
            kw.pop('password')
        super().__init__(*args, **kw)
        self.password = password

    @property
    def password(self):
        return self._password

    @password.setter
    def password(self, password):
        self._password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)

class ToDoStatus(PyEnum):
    TODO = 'todo'
    IN_PROGRESS = 'in_progress'
    DONE = 'done'

    def __str__(self):
        return self.value

class ToDoItem(db.Model):
    __tablename__ = 'todo_item'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)
    status: Mapped[str] = mapped_column(SQLEnum(ToDoStatus), default=ToDoStatus.TODO)

    # 外键
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('user.id'), nullable=False)