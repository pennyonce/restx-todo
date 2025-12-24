from flask_marshmallow import Marshmallow
from marshmallow import fields, validates_schema, ValidationError, validate, validates
from app.models import User, ToDoItem, ToDoStatus
from marshmallow_enum import EnumField

ma = Marshmallow()


class UserSchema(ma.Schema):
    username = fields.String(required=True, validate=validate.Length(min=3, max=100))
    email = fields.Email(required=True)
    password = fields.String(required=True, load_only=True, validate=validate.Length(min=6))


class UserRegisterSchema(ma.Schema):
    """用户注册专用Schema - 包含注册特有的验证逻辑"""
    username = fields.String(required=True, validate=validate.Length(min=3, max=100),
                             error_messages={'required': '用户名不能为空'})
    email = fields.Email(required=True, error_messages={'required': '邮箱不能为空', 'invalid': '邮箱格式不正确'})
    password = fields.String(
        required=True,
        load_only=True,
        validate=validate.Length(min=6, max=50, error='密码长度6-50位'),
        error_messages={'required': '密码不能为空'}
    )
    confirm_password = fields.String(required=True, load_only=True, error_messages={'required': '确认密码不能为空'})

    @validates_schema
    def validate_passwords(self, data, **kwargs):
        """验证两次密码是否一致"""
        if 'password' in data and 'confirm_password' in data:
            if data['password'] != data['confirm_password']:
                raise ValidationError({'confirm_password': '两次输入的密码不一致'})

    @validates('username')
    def validate_username_unique(self, value, **kwargs):
        """验证用户名是否唯一"""
        if User.query.filter_by(username=value).first():
            raise ValidationError('用户名已被注册')

    @validates('email')
    def validate_email_unique(self, value, **kwargs):
        """验证邮箱是否唯一"""
        if User.query.filter_by(email=value).first():
            raise ValidationError('邮箱已被注册')


class UserLoginSchema(ma.Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True, load_only=True)


class ToDoItemSchema(ma.Schema):
    title = fields.String(required=True, validate=validate.Length(min=1, max=200))
    description = fields.String()
    user_id = fields.Integer(dump_only=True)
    status = EnumField(ToDoStatus, by_value=True, load_default=ToDoStatus.TODO)


user_schema = UserSchema()
users_schema = UserSchema(many=True)
user_register_schema = UserRegisterSchema()
user_login_schema = UserLoginSchema()
todo_schema = ToDoItemSchema()
todos_schema = ToDoItemSchema(many=True)
